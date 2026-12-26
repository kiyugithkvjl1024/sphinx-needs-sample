"""原稿の一時コピーを変更し、ビルド後の HTML と監査結果を照合する。"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CoverageTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        docs = self.work / "docs"
        shutil.copytree(ROOT / "docs", docs, ignore=shutil.ignore_patterns("__pycache__", "_build"))
        shutil.copytree(ROOT / "tool", self.work / "tool", ignore=shutil.ignore_patterns("__pycache__", "output"))
        self.scope = json.loads((docs / "run_scope.json").read_text(encoding="utf-8"))
        self.spec = docs / "spec.md"
        self.features = docs / "features"
        self.items = docs / "items.md"
        self.results = docs / "results.md"
        self.rationale = docs / "rationale.py"

    def omit(self, path, *ids):
        text = path.read_text(encoding="utf-8")
        for nid in ids:
            marker = f":id: {nid}\n"
            self.assertEqual(text.count(marker), 1)
            pos = text.index(marker)
            start = text.rindex("```{", 0, pos)
            end = text.index("\n```", pos) + 4
            text = text[:start] + text[end:]
        path.write_text(text, encoding="utf-8")

    def change(self, path, nid, before, after):
        text = path.read_text(encoding="utf-8")
        pos = text.index(f":id: {nid}\n")
        end = text.index("\n```", pos)
        self.assertIn(before, text[pos:end])
        text = text[:pos] + text[pos:end].replace(before, after) + text[end:]
        path.write_text(text, encoding="utf-8")

    def build_and_audit(self, status, *messages, builder="html", absent=()):
        subprocess.run(
            [sys.executable, "-m", "sphinx", "-q", "-W", "-b", builder, "docs", "out"],
            cwd=self.work, check=True,
        )
        self.audit(status, *messages, portable=True, absent=absent)

    def audit(self, status, *messages, portable=False, absent=()):
        args = [sys.executable, "docs/audit_cases.py", "out/needs.json"]
        if portable:
            args.append("--portable")
        result = subprocess.run(
            args,
            cwd=self.work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        self.assertEqual(result.returncode, status, result.stdout)
        for message in messages:
            self.assertIn(message, result.stdout)
        for message in absent:
            self.assertNotIn(message, result.stdout)

    def assert_table(self, heading, nid, present=True):
        html = (self.work / "out/coverage.html").read_text(encoding="utf-8")
        match = re.search(r"<h[2-4]\b[^>]*>" + re.escape(heading), html)
        self.assertIsNotNone(match, heading)
        section = html[match.end():].split("</section>", 1)[0]
        self.assertEqual(bool(re.search(r'href="[^"]*#' + re.escape(nid) + '"', section)),
                         present, f"{heading} {nid}")

    def overview(self):
        html = (self.work / "out/coverage.html").read_text(encoding="utf-8")
        start = re.search(r'<div class="[^"]*\bcoverage-overview\b[^"]*"[^>]*>', html)
        self.assertIsNotNone(start)
        depth = 1
        for tag in re.finditer(r"</?div\b[^>]*>", html[start.end():]):
            depth += -1 if tag.group().startswith("</") else 1
            if depth == 0:
                return html[start.end():start.end() + tag.start()]
        self.fail("概要の終端がありません")

    def assert_overview_coverage(self, *, spec="2/2", req="1/1", design="1/1"):
        overview = self.overview()
        metrics = re.findall(r'<p class="[^"]*\bcoverage-metric\b[^"]*"[^>]*>(.*?)</p>',
                             overview, re.DOTALL)
        self.assertEqual(len(metrics), 3)
        for metric, (label, ratio) in zip(
            metrics, [("仕様", spec), ("要求", req), ("テストが必要な設計", design)]
        ):
            content = re.sub(r"<[^>]*>", " ", metric)
            self.assertIn(label, content)
            self.assertRegex(content, rf"(?<![0-9]){ratio}(?![0-9])")

    def assert_overview_verdict(self, status, passed, *, total=38):
        overview = self.overview()
        verdict = re.search(r'<p class="[^"]*\bverdict-title\b[^"]*"[^>]*>(.*?)</p>',
                            overview, re.DOTALL)
        self.assertIsNotNone(verdict)
        visible = re.sub(r"\s+|<[^>]*>", "", verdict[1])
        self.assertIn(status, visible)
        if status == "完了":
            self.assertNotIn("未完", visible)
        self.assertIn(f"{total}項目中{passed}件合格", visible)

    def test_complete_chain_and_backlinks(self):
        self.build_and_audit(
            0, "監査 OK", "仕様（外部） 2/2", "要求（外部） 1/1", "要テスト設計（単体・外部） 1/1",
        )
        feature_html = (self.work / "out/features/import.html").read_text(encoding="utf-8")
        self.assertIn("1,001行 × 既存出力なし", feature_html)
        self.assertIn("行数超過は出力フォルダを作る前に判定します。", feature_html)
        self.assert_table("省略理由に不備がある観点", "TV_LIMIT", present=False)
        data = json.loads((self.work / "out/needs.json").read_text(encoding="utf-8"))
        rows = data["versions"][data["current_version"]]["needs"]
        self.assertEqual(len(rows), 102)
        skipped = {row["records"][0]: row["id"] for row in rows.values()
                   if row.get("verdict") == "skipped"}
        self.assert_overview_coverage()
        self.assert_overview_verdict("未完" if skipped else "完了", 38 - len(skipped))
        if skipped:
            self.audit(1, "REQ_CSV_IMP 未完", *(f"{cid} {rid} 実行結果 skipped"
                                              for cid, rid in skipped.items()))
            for cid in skipped:
                self.assert_table("対象の結果がない", cid)
                self.assertIn(f'href="items.html#{cid}"', self.overview())
                self.assertIn(f'href="results.html#{skipped[cid]}"', self.overview())
        else:
            self.audit(0, "監査 OK")
        for child, link, *parents in [
            ("SP_CSV", "specifies", "REQ_CSV_IMP"),
            ("DS_CSV", "designs", "SP_CSV"),
            ("SP_RECOVER", "specifies", "REQ_CSV_IMP"),
            ("DS_SAVE", "designs", "SP_RECOVER"),
            ("IMP_BATCH", "implements", "DS_CSV"),
            ("IMP_PY", "implements", "DS_SAVE"),
            ("IMP_INI", "implements", "DS_CSV"),
            ("IMP_MATLAB", "implements", "DS_CSV"),
            ("TC_BATCH", "verifies", "IMP_BATCH", "SP_CSV"),
            ("TC_INI", "verifies", "IMP_INI", "DS_CSV"),
            ("TC_RECOVER", "verifies", "REQ_CSV_IMP", "SP_RECOVER"),
            ("TC_STUB", "verifies", "IMP_MATLAB"),
            ("UT_CONFIG", "targets", "REQ_CSV_IMP"),
            ("TV_CONFIG", "in_spec", "UT_CONFIG"),
            ("TC_INI", "checks", "UT_CONFIG"),
            ("UT_CSV", "targets", "REQ_CSV_IMP"),
            ("TV_DOMAIN", "in_spec", "UT_CSV"),
            ("TC_COL_VALID", "checks", "UT_CSV"),
            ("TC_COL_VALID", "covers", "TV_DOMAIN"),
            ("TC_COL_VALID", "verifies", "IMP_PY"),
            ("UR_COL_VALID", "records", "TC_COL_VALID"),
            ("UT_STUB", "targets", "REQ_CSV_IMP"),
            ("TV_STUB", "in_spec", "UT_STUB"),
            ("TC_STUB", "checks", "UT_STUB"),
            ("TS_IMPORT", "targets", "REQ_CSV_IMP"),
            ("TV_LIMIT", "in_spec", "TS_IMPORT"),
            ("TC_ROWS_1000", "checks", "TS_IMPORT"),
            ("TC_ROWS_1000", "covers", "TV_LIMIT"),
            ("TC_ROWS_1000", "verifies", "SP_CSV"),
            ("ER_ROWS_1000", "records", "TC_ROWS_1000"),
            ("TS_OUTPUT", "targets", "REQ_CSV_IMP"),
            ("TV_STATE", "in_spec", "TS_OUTPUT"),
            ("TC_RECOVER", "checks", "TS_OUTPUT"),
            ("TC_REPLACE", "covers", "TV_STATE"),
            ("ER_REPLACE", "records", "TC_REPLACE"),
        ]:
            self.assertCountEqual(rows[child][link], parents)
            for parent in parents:
                self.assertIn(child, rows[parent][link + "_back"])
        self.assertEqual(rows["DS_CSV"]["design_test"], "required")
        self.assertEqual(rows["DS_SAVE"]["design_test"], "optional")
        self.assertEqual(rows["DS_SAVE"]["verifies_back"], [])
        self.assert_table("テストが必要だが項目がない設計", "DS_SAVE", present=False)

    def test_specification_requires_its_own_external_test_link(self):
        self.change(self.items, "TC_RECOVER", ":verifies: REQ_CSV_IMP, SP_RECOVER",
                    ":verifies: REQ_CSV_IMP")
        self.change(self.items, "TC_COL_VALID", ":verifies: IMP_PY",
                    ":verifies: IMP_PY, SP_RECOVER")
        self.build_and_audit(
            1, "SP_RECOVER 外部テスト項目がない仕様", "仕様（外部） 1/2", "要求（外部） 1/1",
            absent=("REQ_CSV_IMP 外部テスト項目がない要求",),
        )
        self.assert_table("外部テスト項目がない仕様", "SP_RECOVER")
        self.assert_table("外部テスト項目がない要求", "REQ_CSV_IMP", present=False)
        self.assert_overview_coverage(spec="1/2")
        overview = self.overview()
        self.assertIn('href="spec.html#SP_RECOVER"', overview)
        self.assertNotIn('class="trace-example"', overview)

    def test_requirement_requires_its_own_external_test_link(self):
        self.change(self.items, "TC_RECOVER", ":verifies: REQ_CSV_IMP, SP_RECOVER",
                    ":verifies: SP_RECOVER")
        self.change(self.items, "TC_COL_VALID", ":verifies: IMP_PY",
                    ":verifies: IMP_PY, REQ_CSV_IMP")
        self.build_and_audit(
            1, "REQ_CSV_IMP 外部テスト項目がない要求", "仕様（外部） 2/2", "要求（外部） 0/1",
            absent=("SP_RECOVER 外部テスト項目がない仕様",),
        )
        self.assert_table("外部テスト項目がない要求", "REQ_CSV_IMP")
        self.assert_table("外部テスト項目がない仕様", "SP_RECOVER", present=False)
        self.assert_overview_coverage(req="0/1")

    def test_required_design_requires_its_own_test_link(self):
        self.change(self.items, "TC_INI", ":verifies: IMP_INI, DS_CSV", ":verifies: IMP_INI")
        self.build_and_audit(1, "DS_CSV テストが必要な設計に項目がない")
        self.assert_table("テストが必要だが項目がない設計", "DS_CSV")
        self.assert_overview_coverage(design="0/1")
        self.assertIn('href="spec.html#DS_CSV"', self.overview())

    def test_missing_all_targets_exposes_both_gaps(self):
        self.change(self.items, "TC_RECOVER", ":verifies: REQ_CSV_IMP, SP_RECOVER\n", "")
        self.build_and_audit(
            1, "TC_RECOVER 検証対象が要求の本流にない",
            "SP_RECOVER 外部テスト項目がない仕様", "REQ_CSV_IMP 外部テスト項目がない要求",
        )
        self.assert_table("外部テスト項目がない仕様", "SP_RECOVER")
        self.assert_table("外部テスト項目がない要求", "REQ_CSV_IMP")
        self.assert_table("検証対象が要求の本流にない", "TC_RECOVER")

    def test_optional_design_becomes_required(self):
        self.change(self.spec, "DS_SAVE", ":design_test: optional", ":design_test: required")
        self.build_and_audit(
            1, "DS_SAVE テストが必要な設計に項目がない", "要テスト設計（単体・外部） 1/2",
            absent=("DS_CSV テストが必要な設計に項目がない",),
        )
        self.assert_table("テストが必要だが項目がない設計", "DS_SAVE")
        self.assert_table("テストが必要だが項目がない設計", "DS_CSV", present=False)

    def test_incomplete_branches_and_unplanned_requirement(self):
        # 正常な枝が残っていても、途中で止まっている別の枝を検出する。
        with self.spec.open("a", encoding="utf-8") as spec:
            spec.write("\n```{req} 追加要求\n:id: REQ_EXTRA\n```\n")
            spec.write("\n```{spec} 追加仕様\n:id: SP_EXTRA\n:specifies: REQ_CSV_IMP\n```\n")
            spec.write(
                "\n```{design} 追加設計\n:id: DS_EXTRA\n:designs: SP_CSV\n"
                ":design_test: optional\n:test_reason: 結果を外部テストで確認する\n```\n"
            )
        self.build_and_audit(
            1, "REQ_EXTRA 適用表", "REQ_EXTRA 本流の接続先なし spec",
            "SP_EXTRA 本流の接続先なし design", "DS_EXTRA 本流の接続先なし impl",
        )
        for nid in ("REQ_EXTRA", "SP_EXTRA", "DS_EXTRA"):
            self.assert_table("本流の接続先", nid)

    def test_portable_still_requires_platform_records(self):
        self.omit(self.results, "ER_BATCH", "ER_MATLAB", "ER_INPUT_DENIED")
        self.build_and_audit(1, "TC_BATCH 結果なし", "TC_MATLAB 結果なし",
                             "TC_INPUT_DENIED 結果なし", builder="needs")

    def test_portable_rejects_failure_and_unjustified_skip(self):
        # 指定環境で検証可能な権限テストと、依存がなくても除外できない失敗。
        scope = self.work / "docs/run_scope.json"
        for path in (scope, self.results):
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace(self.scope["env"], "Linux-Python3.11-stub-no-matlab"),
                            encoding="utf-8")
        for rid, status in (("ER_MATLAB", "failed"), ("ER_OUTPUT_DENIED", "skipped")):
            text = self.results.read_text(encoding="utf-8").split(f":id: {rid}\n")[1]
            old = text.split(":verdict: ")[1].splitlines()[0]
            self.change(self.results, rid, f":verdict: {old}", f":verdict: {status}")
        self.build_and_audit(1, "TC_MATLAB ER_MATLAB 実行結果 failed",
                             "TC_OUTPUT_DENIED ER_OUTPUT_DENIED 実行結果 skipped", builder="needs")

    def test_missing_component(self):
        self.omit(self.spec, "IMP_INI")
        for cid in ("TC_INI", "TC_INI_BAD"):
            self.change(self.items, cid, ":verifies: IMP_INI", ":verifies: IMP_PY")
        self.build_and_audit(1, "DS_CSV 実装の差分 不足 IMP_INI")
        self.assert_table("本流の接続先", "DS_CSV")

    def test_no_test_specifications(self):
        for path in sorted(self.features.glob("*.md")):
            heading = path.read_text(encoding="utf-8").splitlines()[0]
            self.assertTrue(heading.startswith("# "), heading)
            path.write_text(heading + "\n", encoding="utf-8")
        heading = self.items.read_text(encoding="utf-8").splitlines()[0]
        self.items.write_text(heading + "\n", encoding="utf-8")
        self.results.write_text("# テスト実行結果\n", encoding="utf-8")
        self.build_and_audit(1, "REQ_CSV_IMP テスト仕様なし", "UT_CSV", "TS_IMPORT")
        self.assert_table("テスト仕様が1つもない要求", "REQ_CSV_IMP")

    def test_missing_viewpoint(self):
        self.omit(self.features / "output.md", "TV_STATE")
        self.omit(self.items, "TC_RECOVER", "TC_REPLACE")
        self.omit(self.results, "ER_RECOVER", "ER_REPLACE")
        self.build_and_audit(1, "TS_OUTPUT 必須観点の差分 不足 TV_STATE")
        self.assert_table("必須観点に不足", "TS_OUTPUT")

    def test_view_without_items(self):
        self.omit(self.items, "TC_RECOVER", "TC_REPLACE")
        self.omit(self.results, "ER_RECOVER", "ER_REPLACE")
        self.build_and_audit(1, "TV_STATE テスト項目なし", "TV_STATE 組み合わせ 不足")
        self.assert_table("テスト項目がない観点", "TV_STATE")

    def test_item_without_view(self):
        self.make_all_results_pass()
        self.change(self.items, "TC_COL_VALID", ":covers: TV_DOMAIN\n", "")
        self.build_and_audit(1, "TC_COL_VALID テスト観点に未所属", "TV_DOMAIN 組み合わせ 不足 (あり, 3列)")
        self.assert_table("観点に未所属", "TC_COL_VALID")
        self.assert_overview_verdict("未完", 38)
        self.assertIn('href="#sec-audit-orphan"', self.overview())
        self.assertNotIn('href="#sec-pending"', self.overview())

    def test_cross_spec_and_multiple_views(self):
        self.change(self.items, "TC_COL_VALID", ":covers: TV_DOMAIN", ":covers: TV_LIMIT")
        self.change(self.items, "TC_ROWS_999", ":covers: TV_LIMIT", ":covers: TV_LIMIT, TV_STATE")
        self.build_and_audit(1, "TC_COL_VALID 所属観点が不正", "TC_ROWS_999 所属観点が不正")
        for nid in ("TC_COL_VALID", "TC_ROWS_999"):
            self.assert_table("観点に未所属", nid)

    def test_target_outside_requirement(self):
        with self.spec.open("a", encoding="utf-8") as spec:
            spec.write("\n```{req} 別の要求\n:id: REQ_OTHER\n```\n")
        self.change(self.items, "TC_COL_VALID", ":verifies: IMP_PY", ":verifies: IMP_PY, REQ_OTHER")
        self.build_and_audit(1, "TC_COL_VALID 検証対象が要求の本流にない")
        self.assert_table("検証対象が要求の本流にない", "TC_COL_VALID")

    def test_missing_boundary_case(self):
        self.omit(self.items, "TC_ROWS_1000")
        self.omit(self.results, "ER_ROWS_1000")
        self.build_and_audit(1, "TV_LIMIT 組み合わせ 不足 (1000, なし)",
                             absent=("省略理由なし (1001, なし)", "組み合わせ 不足 (1001, なし)"))
        self.assert_table("組み合わせに不足・余分・重複がある観点", "TV_LIMIT")

    def test_missing_omission_decision(self):
        with self.rationale.open("a", encoding="utf-8") as rationale:
            rationale.write("\ndel DECISIONS['TV_LIMIT']\n")
        self.build_and_audit(1, "TV_LIMIT 省略理由なし (1001, なし)", "REQ_CSV_IMP 未完",
                             absent=("TV_LIMIT 組み合わせ 不足",))
        self.assert_table("省略理由に不備がある観点", "TV_LIMIT")

    def test_blank_omission_reason(self):
        with self.rationale.open("a", encoding="utf-8") as rationale:
            rationale.write(
                "\nDECISIONS['TV_LIMIT'] = Decision(omitted=(Omission((('1001', 'なし'),), '  '),))\n"
            )
        self.build_and_audit(1, "TV_LIMIT 省略理由なし (1001, なし)", builder="needs")

    def test_inconsistent_omission_decision(self):
        with self.rationale.open("a", encoding="utf-8") as rationale:
            rationale.write(
                "\nDECISIONS['TV_LIMIT'] = Decision(omitted=(\n"
                "    Omission((('1001', 'なし'), ('1000', 'なし')), '確認範囲を変更'),\n"
                "    Omission((('1001', 'なし'), ('0', 'なし')), '別の観点で扱う'),\n"
                "))\n"
            )
        self.build_and_audit(
            1, "必須と省略が重複 (1000, なし)", "範囲外の省略 (0, なし)", "省略の重複 (1001, なし)",
            absent=("TV_LIMIT 組み合わせ 不足",),
        )
        self.assert_table("省略理由に不備がある観点", "TV_LIMIT")

    def test_inventory_gaps(self):
        gaps = [
            ("ROWS_1000_EXISTING", "TV_LIMIT", "1000, 5件"),
            ("INPUT_DENIED", "TV_INPUT", "読取不可, 5件"),
            ("CSV_DUP_NAME", "TV_CONTENT", "Name重複, 2"),
            ("LIMIT_ONE_OVER", "TV_INI", "1, 2"),
            ("MATLAB", "TV_BACKEND", "matlab, 1"),
            ("OUTPUT_PARENT_DENIED", "TV_DEST", "新規作成不可, なし"),
        ]
        for name, _, _ in gaps:
            self.omit(self.items, "TC_" + name)
            self.omit(self.results, "ER_" + name)
        self.build_and_audit(1, *(f"{vid} 組み合わせ 不足 ({values})" for _, vid, values in gaps))
        for _, vid, _ in gaps:
            self.assert_table("組み合わせに不足・余分・重複がある観点", vid)

    def test_duplicate_combination_does_not_fill_missing_combination(self):
        self.change(self.items, "TC_COL_VALID", ":csv_bom: あり", ":csv_bom: なし")
        self.build_and_audit(1, "TV_DOMAIN 組み合わせ 不足 (あり, 3列)", "重複 (なし, 3列)")
        self.assert_table("組み合わせに不足・余分・重複がある観点", "TV_DOMAIN")

    def test_allowed_values_do_not_make_every_combination_required(self):
        self.change(self.items, "TC_ROWS_1001", ":prior_output: 5件", ":prior_output: なし")
        self.build_and_audit(1, "TV_LIMIT 組み合わせ 不足 (1001, 5件)", "余分 (1001, なし)")
        self.assert_table("組み合わせに不足・余分・重複がある観点", "TV_LIMIT")

    def test_missing_viewpoint_value(self):
        self.change(self.items, "TC_COL_VALID", ":csv_bom: あり\n", "")
        self.build_and_audit(1, "TC_COL_VALID 観点値が不正", "TV_DOMAIN 組み合わせ 不足 (あり, 3列)")
        self.assert_table("組み合わせに不足・余分・重複がある観点", "TV_DOMAIN")

    def test_stale_condition_despite_complete_combinations(self):
        self.change(self.items, "TC_ROWS_1000", ":stimulus: [[input_conditions()]]",
                    ":stimulus: 入力行数＝999、既存出力＝なし。上限は1,000行。必須3列を備えた CSV を取り込む。")
        self.build_and_audit(1, "TC_ROWS_1000 E1-02 観点値と入力条件が不一致",
                             absent=("TV_LIMIT 組み合わせ 不足",))
        self.assert_table("観点値と入力条件が一致しない項目", "TC_ROWS_1000")

    def test_duplicate_case_number(self):
        self.change(self.items, "TC_COL_VALID", ":case_no: U2-02", ":case_no: U2-01")
        self.build_and_audit(1, "TC_COL_VALID 項目No.が不正")

    def make_all_results_pass(self):
        text = self.results.read_text(encoding="utf-8")
        self.results.write_text(text.replace(":verdict: skipped", ":verdict: passed"),
                                encoding="utf-8")

    def test_overview_when_all_results_pass(self):
        self.make_all_results_pass()
        self.build_and_audit(0, "監査 OK")
        self.audit(0, "監査 OK")
        self.assert_overview_verdict("完了", 38)

    def test_missing_and_failed_results(self):
        self.make_all_results_pass()
        self.omit(self.results, "UR_COL_MISSING", "UR_COL_VALID")
        self.change(self.results, "ER_ROWS_1000", "passed", "failed")
        self.build_and_audit(
            1, "TC_COL_VALID 結果なし", "TC_ROWS_1000 ER_ROWS_1000 実行結果 failed",
            "UT_CSV 未合格", "TS_IMPORT 未合格", "REQ_CSV_IMP 未完",
        )
        self.assert_table("テスト項目なし・結果なし・未合格", "UT_CSV")
        self.assert_table("テスト項目なし・結果なし・未合格", "TS_IMPORT")
        self.assert_table("不合格または実行エラー", "TC_ROWS_1000")
        self.assert_overview_verdict("未完", 35)
        self.assertIn('href="#sec-pending"', self.overview())
        overview = self.overview()
        self.assertIn('href="items.html#TC_COL_VALID"', overview)
        self.assertIn('href="results.html#ER_ROWS_1000"', overview)

    def test_wrong_level_stale_skipped_and_duplicate_results(self):
        self.make_all_results_pass()
        self.change(self.results, "UR_COL_VALID", "TC_COL_VALID", "TC_RECOVER")
        self.change(self.results, "ER_ROWS_999", self.scope["spec_rev"], "stale")
        self.change(self.results, "ER_ROWS_1001", "passed", "skipped")
        self.change(self.results, "ER_MISSING_COL", "TC_MISSING_COL", "TC_ROWS_1000")
        self.build_and_audit(
            1, "UR_COL_VALID TC_RECOVER の結果種別が不正", "TC_ROWS_999 対象の結果なし",
            "TC_ROWS_1001 ER_ROWS_1001 実行結果 skipped", "TC_ROWS_1000 対象の結果が重複",
        )
        self.assert_table("親リンクや結果の種別に不備がある要素", "UR_COL_VALID")
        self.assert_table("対象の結果がない", "TC_ROWS_999")
        self.assert_overview_verdict("未完", 33)
        overview = self.overview()
        for cid in ("TC_ROWS_999", "TC_ROWS_1000", "TC_ROWS_1001", "TC_COL_VALID",
                    "TC_MISSING_COL"):
            self.assertIn(f'href="items.html#{cid}"', overview)
        self.assertNotIn('href="results.html#ER_ROWS_999"', overview)
        self.assertNotIn('href="results.html#ER_ROWS_1000"', overview)
        self.assertIn('href="results.html#ER_ROWS_1001"', overview)

    def test_missing_extra_and_incomplete_expectations(self):
        self.change(self.items, "TC_ROWS_1000", ":exp_exit: 0\n", "")
        self.change(self.items, "TC_STUB", ":exp_count: 1", ":exp_count: 1\n:exp_exit: 0")
        self.change(self.items, "TC_BATCH", ":exp_exit: 0 → 1", ":exp_exit: 0")
        self.build_and_audit(
            1, "TC_ROWS_1000 E1-02 期待値の不備 不足 exp_exit",
            "TC_STUB U3-02 期待値の不備 余分 exp_exit",
            "TC_BATCH E1-05 期待値の不備 exp_exit は2回分必要",
        )
        for nid in ["TC_ROWS_1000", "TC_STUB", "TC_BATCH"]:
            self.assert_table("観測点別の期待値に不備がある項目", nid)
