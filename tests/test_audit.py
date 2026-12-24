"""原稿の一時コピーを変更し、ビルド後の HTML と監査結果を照合する。"""

import json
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
        self.results = docs / "results.md"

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
        section = html.split(f"<h2>{heading}", 1)[1].split("</section>", 1)[0]
        if present:
            self.assertIn(f'#{nid}">', section)
        else:
            self.assertNotIn(f'#{nid}">', section)

    def test_complete_chain_and_backlinks(self):
        self.build_and_audit(
            0, "監査 OK", "仕様（外部） 2/2", "要求（外部） 1/1", "要テスト設計（単体・外部） 1/1",
        )
        data = json.loads((self.work / "out/needs.json").read_text(encoding="utf-8"))
        rows = data["versions"][data["current_version"]]["needs"]
        self.assertEqual(len(rows), 40)
        if self.scope["env"].startswith("Windows-"):
            self.audit(0, "監査 OK")
        else:
            self.audit(1, "TC_BATCH ER_BATCH 実行結果 skipped", "REQ_CSV_IMP 未完")
            self.assert_table("対象の結果がない", "TC_BATCH")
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
            ("UT_IMPORT", "targets", "REQ_CSV_IMP"),
            ("TV_DOMAIN", "in_spec", "UT_IMPORT"),
            ("TC_COL_VALID", "checks", "UT_IMPORT"),
            ("TC_COL_VALID", "covers", "TV_DOMAIN"),
            ("TC_COL_VALID", "verifies", "IMP_PY"),
            ("UR_COL_VALID", "records", "TC_COL_VALID"),
            ("TS_IMPORT", "targets", "REQ_CSV_IMP"),
            ("TV_LIMIT", "in_spec", "TS_IMPORT"),
            ("TC_ROWS_1000", "checks", "TS_IMPORT"),
            ("TC_ROWS_1000", "covers", "TV_LIMIT"),
            ("TC_ROWS_1000", "verifies", "SP_CSV"),
            ("ER_ROWS_1000", "records", "TC_ROWS_1000"),
        ]:
            self.assertCountEqual(rows[child][link], parents)
            for parent in parents:
                self.assertIn(child, rows[parent][link + "_back"])
        self.assertEqual(rows["DS_CSV"]["design_test"], "required")
        self.assertEqual(rows["DS_SAVE"]["design_test"], "optional")
        self.assertEqual(rows["DS_SAVE"]["verifies_back"], [])
        self.assert_table("テストが必要な設計に項目がない", "DS_SAVE", present=False)

    def test_specification_requires_its_own_external_test_link(self):
        self.change(self.spec, "TC_RECOVER", ":verifies: REQ_CSV_IMP, SP_RECOVER",
                    ":verifies: REQ_CSV_IMP")
        self.change(self.spec, "TC_COL_VALID", ":verifies: IMP_PY",
                    ":verifies: IMP_PY, SP_RECOVER")
        self.build_and_audit(
            1, "SP_RECOVER 外部テスト項目がない仕様", "仕様（外部） 1/2", "要求（外部） 1/1",
            absent=("REQ_CSV_IMP 外部テスト項目がない要求",),
        )
        self.assert_table("外部テスト項目がない仕様", "SP_RECOVER")
        self.assert_table("外部テスト項目がない要求", "REQ_CSV_IMP", present=False)

    def test_requirement_requires_its_own_external_test_link(self):
        self.change(self.spec, "TC_RECOVER", ":verifies: REQ_CSV_IMP, SP_RECOVER",
                    ":verifies: SP_RECOVER")
        self.change(self.spec, "TC_COL_VALID", ":verifies: IMP_PY",
                    ":verifies: IMP_PY, REQ_CSV_IMP")
        self.build_and_audit(
            1, "REQ_CSV_IMP 外部テスト項目がない要求", "仕様（外部） 2/2", "要求（外部） 0/1",
            absent=("SP_RECOVER 外部テスト項目がない仕様",),
        )
        self.assert_table("外部テスト項目がない要求", "REQ_CSV_IMP")
        self.assert_table("外部テスト項目がない仕様", "SP_RECOVER", present=False)

    def test_required_design_requires_its_own_test_link(self):
        self.change(self.spec, "TC_INI", ":verifies: IMP_INI, DS_CSV", ":verifies: IMP_INI")
        self.build_and_audit(1, "DS_CSV テストが必要な設計に項目がない")
        self.assert_table("テストが必要な設計に項目がない", "DS_CSV")

    def test_missing_all_targets_exposes_both_gaps(self):
        self.change(self.spec, "TC_RECOVER", ":verifies: REQ_CSV_IMP, SP_RECOVER\n", "")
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
        self.assert_table("テストが必要な設計に項目がない", "DS_SAVE")
        self.assert_table("テストが必要な設計に項目がない", "DS_CSV", present=False)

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

    def test_portable_still_requires_a_batch_record(self):
        self.omit(self.results, "ER_BATCH")
        self.build_and_audit(1, "TC_BATCH 結果なし", builder="needs")

    def test_missing_component(self):
        self.omit(self.spec, "IMP_INI")
        for cid in ("TC_INI", "TC_INI_BAD"):
            self.change(self.spec, cid, ":verifies: IMP_INI", ":verifies: IMP_PY")
        self.build_and_audit(1, "DS_CSV 実装の差分 不足 IMP_INI")
        self.assert_table("本流の接続先", "DS_CSV")

    def test_no_test_specifications(self):
        text = self.spec.read_text(encoding="utf-8").split("## 単体テスト仕様")[0]
        self.spec.write_text(text, encoding="utf-8")
        self.results.write_text("# テスト実行結果\n", encoding="utf-8")
        self.build_and_audit(1, "REQ_CSV_IMP テスト仕様なし", "unit_spec", "external_spec")
        self.assert_table("テスト仕様が一つもない要求", "REQ_CSV_IMP")

    def test_missing_viewpoint(self):
        self.omit(self.spec, "TV_STATE", "TC_RECOVER")
        self.omit(self.results, "ER_RECOVER")
        self.build_and_audit(1, "TS_IMPORT 必須観点の差分 不足 state")
        self.assert_table("必須観点に不足", "TS_IMPORT")

    def test_view_without_items(self):
        self.omit(self.spec, "TC_RECOVER")
        self.omit(self.results, "ER_RECOVER")
        self.build_and_audit(1, "TV_STATE テスト項目なし", "TV_STATE 網羅項目 不足 recover")
        self.assert_table("テスト項目がない観点", "TV_STATE")

    def test_item_without_view(self):
        self.change(self.spec, "TC_COL_VALID", ":covers: TV_DOMAIN\n", "")
        self.build_and_audit(1, "TC_COL_VALID テスト観点に未所属", "TV_DOMAIN 網羅項目 不足 valid")
        self.assert_table("観点に未所属", "TC_COL_VALID")

    def test_cross_spec_and_multiple_views(self):
        self.change(self.spec, "TC_COL_VALID", ":covers: TV_DOMAIN", ":covers: TV_LIMIT")
        self.change(self.spec, "TC_ROWS_999", ":covers: TV_LIMIT", ":covers: TV_LIMIT, TV_STATE")
        self.build_and_audit(1, "TC_COL_VALID 所属観点が不正", "TC_ROWS_999 所属観点が不正")
        for nid in ("TC_COL_VALID", "TC_ROWS_999"):
            self.assert_table("観点に未所属", nid)

    def test_target_outside_requirement(self):
        with self.spec.open("a", encoding="utf-8") as spec:
            spec.write("\n```{req} 別の要求\n:id: REQ_OTHER\n```\n")
        self.change(self.spec, "TC_COL_VALID", ":verifies: IMP_PY", ":verifies: IMP_PY, REQ_OTHER")
        self.build_and_audit(1, "TC_COL_VALID 検証対象が要求の本流にない")
        self.assert_table("検証対象が要求の本流にない", "TC_COL_VALID")

    def test_missing_boundary_case(self):
        self.omit(self.spec, "TC_ROWS_1000")
        self.omit(self.results, "ER_ROWS_1000")
        self.build_and_audit(1, "TV_LIMIT 網羅項目 不足 at", builder="needs")

    def test_missing_and_failed_results(self):
        self.omit(self.results, "UR_COL_MISSING", "UR_COL_VALID")
        self.change(self.results, "ER_ROWS_1000", "passed", "failed")
        self.build_and_audit(
            1, "TC_COL_VALID 結果なし", "TC_ROWS_1000 ER_ROWS_1000 実行結果 failed",
            "UT_IMPORT 未合格", "TS_IMPORT 未合格", "REQ_CSV_IMP 未完",
        )
        self.assert_table("テスト項目なし・結果なし・未合格", "UT_IMPORT")
        self.assert_table("テスト項目なし・結果なし・未合格", "TS_IMPORT")
        self.assert_table("失敗または実行エラー", "TC_ROWS_1000")

    def test_wrong_level_stale_skipped_and_duplicate_results(self):
        self.change(self.results, "UR_COL_VALID", "TC_COL_VALID", "TC_RECOVER")
        self.change(self.results, "ER_ROWS_999", self.scope["spec_rev"], "stale")
        self.change(self.results, "ER_ROWS_1001", "passed", "skipped")
        self.change(self.results, "ER_MISSING_COL", "TC_MISSING_COL", "TC_ROWS_1000")
        self.build_and_audit(
            1, "UR_COL_VALID TC_RECOVER の結果種別が不正", "TC_ROWS_999 対象の結果なし",
            "TC_ROWS_1001 ER_ROWS_1001 実行結果 skipped", "TC_ROWS_1000 対象の結果が重複",
        )
        self.assert_table("親リンクや結果の種別が不正", "UR_COL_VALID")
        self.assert_table("対象の結果がない", "TC_ROWS_999")
