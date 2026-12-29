"""項目原稿とテストコードの対応、観測値の取り違えを確認する。"""

import tempfile
import unittest
from pathlib import Path

import test_tool as tool
from tool.main import load_config, DEFAULT_CONFIG, DEFAULT_LOG, DEFAULT_OUTPUT


class ExpectationTests(unittest.TestCase):
    def test_default_paths(self):
        self.assertEqual(load_config(DEFAULT_CONFIG), (DEFAULT_OUTPUT, DEFAULT_LOG))

    def test_generated_results_are_an_independent_document(self):
        from record_results import render

        scope = dict(env="fixture", run="fixture", tool_ver="fixture", spec_rev="fixture")
        intro = render(scope, [], {}).split("**合格", 1)[0]
        self.assertTrue(intro.startswith("---\norphan: true\n---\n\n# テスト実行結果\n"))
        self.assertIn("独立した文書", intro)
        for target in ("index", "spec", "coverage"):
            with self.subTest(target=target):
                self.assertIn(f"{{doc}}`{target}`", intro)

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
