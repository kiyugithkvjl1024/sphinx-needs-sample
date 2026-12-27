"""原稿の一時コピーを変更し、ビルド後の HTML と監査結果を照合する。"""

import dataclasses
import json
from copy import deepcopy
import re
from shutil import copytree, ignore_patterns
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class CoverageTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        docs = ROOT / "docs"
        # 不備を作るケースでは共有原稿を編集せず、一時コピーを使う。
        copytree(docs, self.work / "docs", ignore=ignore_patterns("__pycache__", "_build"))
        copytree(ROOT / "tool", self.work / "tool", ignore=ignore_patterns("__pycache__", "output"))
        self.items = self.work / "docs/items.md"
        self.results = self.work / "docs/results.md"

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

    def build_and_audit(self, status, *messages, absent=()):
        subprocess.run(
            [sys.executable, "-m", "sphinx", "-q", "-W", "-b", "html", "docs", "out"],
            cwd=self.work, check=True,
        )
        self.audit(status, *messages, absent=absent)

    def audit(self, status, *messages, absent=()):
        result = subprocess.run(
            [sys.executable, "docs/audit_cases.py", "out/needs.json"],
            cwd=self.work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        self.assertEqual(result.returncode, status, result.stdout)
        for message in messages:
            self.assertIn(message, result.stdout)
        for message in absent:
            self.assertNotIn(message, result.stdout)

    def html(self):
        return (self.work / "out/coverage.html").read_text(encoding="utf-8")

    def trace_row(self, nid):
        rows = re.findall(r'<tr\b[^>]*id="trace-' + re.escape(nid) + r'"[^>]*>(.*?)</tr>',
                          self.html(), re.DOTALL)
        self.assertEqual(len(rows), 1, nid)
        return rows[0]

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

    def assert_overview_coverage(self, *, spec, req="3/3", design="2/2"):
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

    def assert_overview_verdict(self, status, passed, *, total):
        overview = self.overview()
        verdict = re.search(r'<p class="[^"]*\bverdict-title\b[^"]*"[^>]*>(.*?)</p>',
                            overview, re.DOTALL)
        self.assertIsNotNone(verdict)
        visible = re.sub(r"\s+|<[^>]*>", "", verdict[1])
        self.assertIn(status, visible)
        if status == "完了":
            self.assertNotIn("未完", visible)
        self.assertIn(f"{total}項目中{passed}件合格", visible)

    def rows(self):
        return read_needs(self.work / "out/needs.json")

    def test_complete_chain_and_backlinks(self):
        self.build_and_audit(0, "監査 OK")
        rows = self.rows()
        specifications = [n for n in rows.values() if n["type"] == "spec"]
        cases = [n for n in rows.values() if n["type"] == "test"]
        self.assertGreater(len(specifications), 10)
        for specification in specifications:
            self.assertTrue(specification["designs_back"], specification["id"])
            for did in specification["designs_back"]:
                self.assertIn(specification["id"], rows[did]["designs"])
                self.assertTrue(rows[did]["implements_back"], did)
        for case in cases:
            rid, = case["records_back"]
            self.assertEqual(rows[rid]["records"], [case["id"]])
            self.assertEqual(rows[rid]["verdict"], "passed")
        ratio = f"{len(specifications)}/{len(specifications)}"
        self.assert_overview_coverage(spec=ratio)
        self.assert_overview_verdict("完了", len(cases), total=len(cases))
        self.assertNotIn('class="audit-findings', self.html())
        self.assertEqual(len(re.findall(r'id="trace-SP_', self.html())), len(specifications))
        row = self.trace_row("SP_ADD")
        for url in ("spec.html#REQ_MODEL", "spec.html#DS_MODEL", "spec.html#IMP_STUB",
                    "items.html#TC_ADD", "results.html#ER_ADD", "features/blocks.html#UT_MODEL"):
            self.assertIn(f'href="{url}"', row)

    def test_specification_requires_its_own_external_test_link(self):
        self.change(self.items, "TC_ADD", "REQ_MODEL, SP_ADD,", "REQ_MODEL,")
        # 同じ要求に外部テストが残っていても、個別仕様の未網羅が表に出る。
        self.build_and_audit(1, "SP_ADD 外部テスト項目がない仕様",
                             absent=("REQ_MODEL 外部テスト項目がない要求",))
        total = sum(n["type"] == "spec" for n in self.rows().values())
        row = self.trace_row("SP_ADD")
        self.assertIn("直接リンクなし", row)
        self.assertNotIn('href="items.html#TC_ADD"', row)
        self.assert_overview_coverage(spec=f"{total - 1}/{total}")
        self.assertIn("外部テスト項目がない仕様", self.html())

    def test_missing_boundary_case_and_failed_result(self):
        self.omit(self.items, "TC_SUB")
        self.omit(self.results, "ER_SUB")
        self.change(self.results, "ER_ADD", ":verdict: passed", ":verdict: failed")
        self.build_and_audit(1, "TV_MODEL 組み合わせ 不足 (減算, 2)",
                             "TC_ADD ER_ADD 実行結果 failed", "REQ_MODEL 未完")
        self.assertIn("組み合わせ 不足 (減算, 2)", self.html())
        self.assertIn('href="features/model.html#TV_MODEL"', self.html())
        self.assertIn('href="results.html#ER_ADD"', self.trace_row("SP_ADD"))
        self.assertIn("不合格", self.trace_row("SP_ADD"))
        self.assertIn('href="#sec-audit"', self.overview())
        total = sum(n["type"] == "test" for n in self.rows().values())
        self.assert_overview_verdict("未完", total - 1, total=total)

    def test_old_result_is_not_linked_as_current_evidence(self):
        scope = json.loads((self.work / "docs/run_scope.json").read_text(encoding="utf-8"))
        self.build_and_audit(0, "監査 OK")
        self.change(self.results, "ER_ADD", ":run: " + scope["run"], ":run: historical-run")
        self.build_and_audit(1, "TC_ADD 対象の結果なし")
        row = self.trace_row("SP_ADD")
        self.assertIn("判定不能", row)
        self.assertIn('href="items.html#TC_ADD"', row)
        self.assertNotIn('href="results.html#ER_ADD"', row)


def read_needs(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["versions"][data["current_version"]]["needs"]


class AuditTest(unittest.TestCase):
    """一度ビルドした項目と結果を使い、各監査規則の異常系を独立に確認する。"""

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.output = Path(temp.name)
        subprocess.run(
            [sys.executable, "-m", "sphinx", "-q", "-W", "-b", "needs", "docs", str(cls.output)],
            cwd=ROOT, check=True,
        )
        cls.baseline = read_needs(cls.output / "needs.json")
        sys.path.insert(0, str(ROOT / "docs"))
        try:
            import audit_cases
        finally:
            sys.path.pop(0)
        cls.auditor = audit_cases

    def setUp(self):
        self.rows = deepcopy(self.baseline)

    def report(self):
        _, findings, accepted = self.auditor.audit_report(self.rows.values())
        return findings, accepted

    def test_requirement_requires_its_own_external_test_link(self):
        for item in self.rows.values():
            if item["type"] == "test" and "REQ_MODEL" in item["verifies"]:
                item["verifies"].remove("REQ_MODEL")
        findings, _ = self.report()
        self.assertEqual(set(findings["req_gap"]), {"REQ_MODEL"})
        self.assertFalse(findings["spec_gap"])

    def test_required_design_needs_direct_link(self):
        for item in self.rows.values():
            if item["type"] == "test" and "DS_PARSE" in item["verifies"]:
                item["verifies"].remove("DS_PARSE")
                if not item["verifies"]:
                    item["verifies"] = ["IMP_PARSE"]
        findings, _ = self.report()
        self.assertEqual(set(findings["design_gap"]), {"DS_PARSE"})
        self.assertFalse(findings["spec_gap"])

    def test_optional_design_becomes_required(self):
        self.rows["DS_FORM"]["design_test"] = "required"
        findings, _ = self.report()
        self.assertIn("DS_FORM", findings["design_gap"])
        self.assertIn("REQ_INPUT", findings["open"])

    def test_multi_parent_design_preserves_each_branch(self):
        parents = self.rows["DS_MODEL"]["designs"]
        self.assertGreater(len(parents), 1)
        dropped = parents.pop()
        findings, _ = self.report()
        self.assertIn(dropped, findings["chain"])
        self.assertFalse(set(parents) & findings["chain"].keys())
        self.assertNotIn("DS_MODEL", findings["links"])

    def test_invalid_design_parent_is_not_used_for_coverage(self):
        for extra in ["SP_DIGIT", "SP_UNKNOWN", "IMP_STUB", "SP_ADD"]:
            with self.subTest(extra=extra):
                original = self.rows["DS_MODEL"]["designs"]
                self.rows["DS_MODEL"]["designs"] = [*original, extra]
                findings, _ = self.report()
                self.assertIn("DS_MODEL", findings["links"])
                self.assertTrue(set(original) <= findings["chain"].keys())
                self.assertIn("DS_MODEL", findings["design_gap"])
                self.rows["DS_MODEL"]["designs"] = original

    def test_every_implementation_is_required(self):
        del self.rows["IMP_INI"]
        findings, _ = self.report()
        self.assertIn("不足 IMP_INI", findings["chain"]["DS_FORM"])

    def test_missing_test_specification_and_unplanned_requirement(self):
        del self.rows["UT_MODEL"]
        del self.rows["TS_MODEL"]
        self.rows["REQ_NEW"] = {"id": "REQ_NEW", "type": "req"}
        findings, _ = self.report()
        self.assertIn("REQ_MODEL", findings["untested"])
        self.assertIn("REQ_MODEL", findings["levels"])
        self.assertIn("REQ_NEW", findings["levels"])
        self.assertIn("REQ_NEW", findings["chain"])

    def test_required_view_is_missing(self):
        del self.rows["TV_MODEL"]
        findings, _ = self.report()
        self.assertIn("不足 TV_MODEL", findings["views"]["TS_MODEL"])
        self.assertIn("TC_ADD", findings["orphan"])

    def test_view_without_items(self):
        self.rows = {nid: node for nid, node in self.rows.items()
                     if node["type"] != "test" or node["covers"] != ["TV_MODEL"]}
        findings, _ = self.report()
        self.assertIn("TV_MODEL", findings["empty"])
        self.assertIn("TV_MODEL", findings["items"])

    def test_item_without_view_keeps_result_and_reports_orphan(self):
        self.rows["TC_ADD"]["covers"] = []
        findings, accepted = self.report()
        self.assertIn("TC_ADD", findings["orphan"])
        self.assertEqual(accepted["TC_ADD"]["verdict"], "passed")
        self.assertIn("REQ_MODEL", findings["open"])
        self.assertFalse(findings["pending"])

    def test_wrong_view_or_target(self):
        self.rows["TC_ADD"]["covers"] = ["TV_DIGIT"]
        self.rows["TC_SUB"]["verifies"].append("SP_DIGIT")
        findings, _ = self.report()
        self.assertIn("TC_ADD", findings["orphan"])
        self.assertIn("TC_SUB", findings["target"])
        self.assertIn("SP_SUB", findings["spec_gap"])

    def test_duplicate_combination_does_not_fill_missing_combination(self):
        row = self.rows["TC_SUB"]
        row["operator_name"] = self.rows["TC_ADD"]["operator_name"]
        findings, _ = self.report()
        message = findings["items"]["TV_MODEL"]
        self.assertIn("不足 (減算, 2)", message)
        self.assertIn("重複 (加算, 2)", message)

    def test_missing_omission_reason(self):
        decisions = dict(self.auditor.DECISIONS)
        decision = decisions["TV_MODEL"]
        self.assertTrue(decision.omitted)
        decisions["TV_MODEL"] = dataclasses.replace(decision, omitted=())
        with patch.object(self.auditor, "DECISIONS", decisions):
            findings, _ = self.report()
        self.assertIn("省略理由なし", findings["omissions"]["TV_MODEL"])
        self.assertFalse(findings["items"])

    def test_omission_must_not_hide_required_combination(self):
        decisions = dict(self.auditor.DECISIONS)
        decision = decisions["TV_MODEL"]
        example = decision.omitted[0]
        extra = dataclasses.replace(example, cases=(("減算", "2"),))
        decisions["TV_MODEL"] = dataclasses.replace(decision, omitted=(*decision.omitted, extra))
        del self.rows["TC_SUB"]
        with patch.object(self.auditor, "DECISIONS", decisions):
            findings, _ = self.report()
        self.assertIn("必須と省略が重複", findings["omissions"]["TV_MODEL"])
        self.assertIn("不足 (減算, 2)", findings["items"]["TV_MODEL"])

    def test_editing_omissions_do_not_cover_missing_double_delete(self):
        decisions = dict(self.auditor.DECISIONS)
        for vid in ("TV_DELETE", "TV_CLEAR"):
            decisions[vid] = dataclasses.replace(decisions[vid], omitted=())
        del self.rows["TC_BACK_REPEAT"]
        with patch.object(self.auditor, "DECISIONS", decisions):
            findings, _ = self.report()
        self.assertIn("省略理由なし (削除, 空, 2回)", findings["omissions"]["TV_DELETE"])
        self.assertIn("省略理由なし (クリア, 1文字, 2回)", findings["omissions"]["TV_CLEAR"])
        self.assertIn("8+2⌫⌫", findings["items"]["TV_DELETE"])

    def test_invalid_viewpoint_condition_and_number(self):
        self.rows["TC_ADD"]["operator_name"] = ""
        self.rows["TC_SUB"]["stimulus"] = "古い入力条件"
        self.rows["TC_SUB"]["case_no"] = self.rows["TC_ADD"]["case_no"]
        findings, _ = self.report()
        self.assertIn("TC_ADD", findings["values"])
        self.assertIn("TC_SUB", findings["condition"])
        self.assertTrue({"TC_ADD", "TC_SUB"} <= findings["number"].keys())

    def test_missing_extra_and_incomplete_expectations(self):
        self.rows["TC_ADD"]["exp_block"] = ""
        self.rows["TC_SUB"]["exp_preview"] = "旧モデル → 新モデル"
        fields = self.auditor.EXPECTATIONS["TS_MODEL"]
        extra = next(k for k in self.auditor.EXPECTATION_FIELDS if k not in fields)
        self.rows["TC_ADD"][extra] = "不要な値"
        findings, _ = self.report()
        self.assertIn("不足 exp_block", findings["expectations"]["TC_ADD"])
        self.assertIn(f"余分 {extra}", findings["expectations"]["TC_ADD"])
        self.assertIn("exp_preview は1回分必要", findings["expectations"]["TC_SUB"])

    def test_result_must_match_scope_and_type(self):
        self.rows["ER_ADD"]["spec_rev"] = "stale"
        self.rows["ER_SUB"]["type"] = "unit_result"
        del self.rows["ER_MUL"]
        findings, accepted = self.report()
        for cid in ("TC_ADD", "TC_SUB", "TC_MUL"):
            self.assertIn(cid, findings["unknown"])
            self.assertNotIn(cid, accepted)
        self.assertIn("ER_SUB", findings["links"])
        self.assertIn("TS_MODEL", findings["pending"])

    def test_duplicate_result_and_nonpass_verdicts(self):
        self.rows["ER_ADD_COPY"] = {**self.rows["ER_ADD"], "id": "ER_ADD_COPY"}
        self.rows["ER_SUB"]["verdict"] = "skipped"
        self.rows["ER_MUL"]["verdict"] = "error"
        findings, accepted = self.report()
        self.assertIn("対象の結果が重複", findings["unknown"]["TC_ADD"])
        self.assertNotIn("TC_ADD", accepted)
        self.assertIn("skipped", findings["unknown"]["TC_SUB"])
        self.assertIn("error", findings["failed"]["TC_MUL"])
        self.assertIn("REQ_MODEL", findings["open"])

    def test_portable_audit_rejects_skipped_result(self):
        self.rows["ER_ADD"]["verdict"] = "skipped"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "needs.json"
            path.write_text(json.dumps({"current_version": "sample", "versions": {
                "sample": {"needs": self.rows},
            }}), encoding="utf-8")
            process = subprocess.run(
                [sys.executable, "docs/audit_cases.py", str(path), "--portable"],
                cwd=ROOT, capture_output=True, text=True,
            )
        self.assertEqual(process.returncode, 1, process.stdout + process.stderr)
        self.assertIn("TC_ADD ER_ADD 実行結果 skipped", process.stdout)


if __name__ == "__main__":
    unittest.main()
