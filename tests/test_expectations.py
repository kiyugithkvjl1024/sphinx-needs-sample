"""項目原稿とテストコードの対応、観測値の取り違えを確認する。"""

import tempfile
import unittest
from pathlib import Path

import test_tool as tool
from tool.main import load_config, DEFAULT_CONFIG, DEFAULT_LOG, DEFAULT_OUTPUT


class ExpectationTests(unittest.TestCase):
    def test_default_paths(self):
        self.assertEqual(load_config(DEFAULT_CONFIG), (DEFAULT_OUTPUT, DEFAULT_LOG))

    def test_report_refresh_preserves_other_sections_and_sets_cover_versions(self):
        from record_results import render

        scope = dict(env="test-env", run="test-run", tool_ver="target-ver", spec_rev="base-ver")
        template = (
            "# 報告書\n\n<!-- record_results:cover-start -->\n古い表紙\n<!-- record_results:cover-end -->"
            "\n\n## テスト方針と範囲\n\n手書きの説明。\n\n<!-- record_results:records-start -->"
            "\n古い結果\n<!-- record_results:records-end -->\n\n末尾の注記。\n"
        )
        actual = render(scope, [], {}, template)
        self.assertIn("| 土台のテスト仕様書 Ver | `base-ver`", actual)
        self.assertIn("| テスト対象 Ver | `target-ver`", actual)
        self.assertIn("| 実行環境 | `test-env`", actual)
        self.assertIn("| 実行回（UTC） | `test-run`", actual)
        self.assertIn("| 版区分 | 現行版（{doc}`報告書一覧 <report>`） |", actual)
        self.assertIn("{doc}`テスト仕様書 <index>`・{doc}`テスト項目一覧 <items>`", actual)
        self.assertNotIn("古い表紙", actual)
        self.assertNotIn("古い結果", actual)
        self.assertTrue(actual.startswith("# 報告書\n\n"))
        self.assertIn("## テスト方針と範囲\n\n手書きの説明。", actual)
        self.assertTrue(actual.endswith("\n\n末尾の注記。\n"))
        self.assertEqual(render(scope, [], {}, actual), actual)

    def test_report_records_render_all_outcomes_in_nested_dropdowns(self):
        from record_results import render

        scope = dict(env="fixture", run="fixture", tool_ver="fixture", spec_rev="fixture")
        unit = tool.UnitTests("test_TC_MIN")
        external = tool.ExternalTests("test_TC_ADD")
        skipped = tool.ExternalTests("test_TC_SUB")
        error = tool.ExternalTests("test_TC_DIV")
        tests = [unit, external, skipped, error]
        actual = render(scope, tests, {
            unit: ("passed", ""), external: ("failed", "AssertionError"),
            skipped: ("skipped", "画面なし"), error: ("error", "RuntimeError"),
        }, ("<!-- record_results:cover-start -->\n<!-- record_results:cover-end -->\n"
            "<!-- record_results:records-start -->\n<!-- record_results:records-end -->\n"))
        self.assertIn("**合格 1件** / **不合格 1件** / **実行エラー 1件** / **未実施 1件**", actual)
        self.assertIn(":::::{dropdown} 6. 実行結果レコード\n\n:::{dropdown} 6.1. 一覧表", actual)
        self.assertIn(":::{dropdown} 6.1. 一覧表\n\n```{needtable}", actual)
        self.assertIn("::::{dropdown} 6.2. 単体テスト\n\n全1件（すべて合格）。\n\n"
                      ":::{dropdown} 合格｜U1-01\n", actual)
        self.assertIn("::::{dropdown} 6.3. 外部テスト\n\n"
                      "全3件（合格 0件／不合格 1件／実行エラー 1件／未実施 1件）。", actual)
        self.assertIn(":::{dropdown} 不合格｜E2-01\n", actual)
        self.assertIn(":verdict: failed", actual)
        self.assertIn(":::{dropdown} 未実施｜E2-02\n", actual)
        self.assertIn("**skipped**（画面なし）", actual)
        self.assertIn(":::{dropdown} 実行エラー｜E2-04\n", actual)
        self.assertIn(":id: ER_DIV\n:records: TC_DIV", actual)
        self.assertIn("**error**（RuntimeError）", actual)
        self.assertIn("\n::::\n\n:::::\n\n<!-- record_results:records-end -->", actual)

    def test_report_rejects_invalid_generation_markers(self):
        from record_results import replace_generated

        start = "<!-- record_results:cover-start -->\n"
        end = "<!-- record_results:cover-end -->\n"
        for template in (start, end, start + start + end, start + end + end, end + start):
            with self.subTest(template=template):
                with self.assertRaisesRegex(ValueError, "生成マーカー"):
                    replace_generated(template, "cover", "内容")

    def test_common_fixture_matches_driver(self):
        from docs.case_defaults import DEFAULTS
        self.assertEqual(DEFAULTS["formula"], "8+2")
        self.assertEqual(tool.OPERATORS[DEFAULTS["operator_name"]], "+")
        self.assertEqual(DEFAULTS["right_value"], "2")
        self.assertEqual((DEFAULTS["prior"], DEFAULTS["history"]), ("なし", "なし"))

    def test_cases_have_one_driver_and_exact_fields(self):
        from docs.matrix import EXPECTATIONS, PLAN

        rows = tool.read_cases(tool.ITEMS)
        methods = [method.removeprefix("test_") for cls in (tool.UnitTests, tool.ExternalTests)
                   for method in unittest.defaultTestLoader.getTestCaseNames(cls)]
        self.assertCountEqual(methods, list(rows))
        self.assertEqual({sid: tuple(feature.sections) for plan in PLAN.values()
                          for sid, feature in plan.items()}, tool.DRIVERS)
        for row in rows.values():
            self.assertEqual({key for key in row if key.startswith("exp_")},
                             set(EXPECTATIONS[row["checks"]]))

    def test_wrong_expectation_or_input_fails(self):
        row = tool.read_cases(tool.ITEMS)["TC_BLOCK_ADD"]
        for change in ({"exp_block": "Divide"}, {"operator_name": "減算"},
                       {"exp_layout": "未知"}, {"exp_extra": "不要"}, {"input_note": "既存モデルあり"}):
            with self.subTest(change=change), self.assertRaises(AssertionError):
                tool.make_test({**row, **change}, tool.observe_unit)(self)

    def test_missing_observation_fails(self):
        row = tool.read_cases(tool.ITEMS)["TC_ADD"]
        with self.assertRaises(AssertionError):
            tool.make_test(row, lambda test, data: {"exp_block": "Add"})(self)

    def test_duplicate_cases_and_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "items.md"
            sample = "```{test} 演算\n:id: TC_ADD\n:exp_block: Add\n```\n"
            for text in (sample * 2, sample.replace("Add", "Add\n:exp_block: Divide"),
                         sample.replace(":exp_block: Add\n", ""), sample[:-4]):
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    tool.read_cases(path)
