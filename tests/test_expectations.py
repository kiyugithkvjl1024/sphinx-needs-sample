"""期待値を変えると、対応する確認が失敗することを検証する。"""

import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import record_results
import test_tool


class ExpectationTests(unittest.TestCase):
    def test_item_ids_match_executable_tests(self):
        items = test_tool.read_expectations(test_tool.ITEMS)
        ids = [
            name.removeprefix("test_")
            for cls in (test_tool.UnitTests, test_tool.ExternalTests)
            for name in unittest.defaultTestLoader.getTestCaseNames(cls)
        ]
        self.assertCountEqual(ids, items.keys())

    def run_with_changed_item(self, item_id, replace, field, test_class):
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / "items.md"
            source = test_tool.ITEMS.read_text(encoding="utf-8")
            marker = f"\n:id: {item_id}\n"
            start = source.index(marker)
            end = source.index("\n```", start)
            old = source[start:end]
            new = replace(old)
            self.assertNotEqual(old, new)
            document.write_text(source[:start] + new + source[end:], encoding="utf-8")
            with patch.object(test_tool, "ITEMS", document):
                output = io.StringIO()
                result = unittest.TextTestRunner(stream=output).run(test_class(f"test_{item_id}"))
        self.assertEqual(result.testsRun, 1, output.getvalue())
        self.assertEqual(len(result.failures), 1, output.getvalue())
        self.assertIn(field, result.failures[0][1])

    def test_mismatched_stdout_fails_cli_test(self):
        self.run_with_changed_item(
            "TC_ROWS_999",
            lambda text: text.replace("count=999 backend=stub", "count=998 backend=stub"),
            "exp_stdout",
            test_tool.ExternalTests,
        )

    def test_missing_expectation_fails_unit_test(self):
        self.run_with_changed_item(
            "TC_STUB",
            lambda text: text.replace("\n:exp_count: 1\n", "\n"),
            "exp_count",
            test_tool.UnitTests,
        )

    def test_missing_observation_fails_unit_test(self):
        self.run_with_changed_item(
            "TC_STUB",
            lambda text: text + "\n:exp_other: 1",
            "exp_other",
            test_tool.UnitTests,
        )

    def test_omitting_observation_call_fails_instead_of_passing(self):
        with patch.object(test_tool.UnitTests, "test_TC_STUB", lambda self: None):
            output = io.StringIO()
            result = unittest.TextTestRunner(stream=output).run(test_tool.UnitTests("test_TC_STUB"))
        self.assertEqual(len(result.failures), 1, output.getvalue())
        self.assertIn("観測結果の照合が行われていません", result.failures[0][1])

    def test_reversed_exit_codes_fail_recovery_test(self):
        self.run_with_changed_item(
            "TC_RECOVER",
            lambda text: text.replace(":exp_exit: 1 → 0", ":exp_exit: 0 → 1"),
            "exp_exit",
            test_tool.ExternalTests,
        )

    def test_error_before_observation_remains_an_error(self):
        with patch.object(test_tool, "import_signals", side_effect=OSError):
            test = test_tool.UnitTests("test_TC_STUB")
            runner = unittest.TextTestRunner(stream=io.StringIO(), resultclass=record_results.Recorder)
            result = runner.run(test)
        self.assertEqual(result.outcomes[test], ("error", "OSError"))
