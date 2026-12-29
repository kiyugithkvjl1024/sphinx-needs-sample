"""報告書の再実行と改版を一時ディレクトリで検証する。"""

import json
from pathlib import Path
import shutil
import tempfile
import unittest

import record_results as recorder
import report_history as history


class ReportHistoryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.docs = Path(folder.name)
        for path in [*recorder.DOCS.glob("report*.md"), recorder.DOCS / "report_snapshot.json",
                     recorder.DOCS / "omissions.md"]:
            shutil.copyfile(path, self.docs / path.name)
        self.scope = json.loads((recorder.DOCS / "run_scope.json").read_bytes())
        self.cases = recorder.read_cases(recorder.ITEMS)
        self.tests = [test for cls in recorder.GROUPS
                      for test in unittest.defaultTestLoader.loadTestsFromTestCase(cls)]

    def books(self):
        return {path.stem: path.read_bytes() for path in self.docs.glob("report_*.md")}

    def record(self, **changes):
        scope = dict(self.scope, **changes)
        outcomes = {test: ("passed", "") for test in self.tests}
        history.update_books(self.docs, self.scope, scope, self.cases,
                             dict.fromkeys(self.cases, "合格"),
                             lambda template: recorder.render(scope, self.tests, outcomes, template))
        history.check_books(self.docs, scope, self.cases, recorder.LABELS)
        self.scope = scope

    def test_same_base_updates_one_book_even_when_tool_changes(self):
        original = self.books()
        self.record(tool_ver="111111111111", run="20300101T000000.000000Z")
        name = history.book_name(self.scope["spec_rev"])
        updated = self.books()
        self.assertEqual(original.keys(), updated.keys())
        self.assertIn("| テスト対象 Ver | `111111111111`", updated[name].decode())
        policy = "1.1. テスト方針\n\n"
        self.assertEqual(updated[name].decode().split(policy)[1].split("\n:::", 1)[0],
                         original[name].decode().split(policy)[1].split("\n:::", 1)[0])
        self.assertEqual([k for k in updated if updated[k] != original[k]], [name])

    def test_new_base_freezes_previous_values_and_ids_only_once(self):
        original = self.books()
        old = history.book_name(self.scope["spec_rev"])
        self.cases["TC_MIN"]["exp_left"] = "次版の値"
        self.record(spec_rev="222222222222", run="20300102T000000.000000Z")
        books = self.books()
        self.assertEqual(len(books), len(original) + 1)
        frozen = books[old].decode()
        self.assertIn("| 版区分 | 過去版", frozen)
        self.assertIn("U1-01 | 0+0 | (0, +, 0)", frozen)
        self.assertNotIn("次版の値", frozen)
        for directive in ("```{needtable}", "```{unit_result}", "```{external_result}", "{need}`", "{{ defaults."):
            self.assertNotIn(directive, frozen)
        self.assertEqual(frozen.count("実行記録　`"), len(self.cases))
        self.assertEqual(frozen.count("記録 ID　`"), len(self.cases))
        self.record(spec_rev="333333333333", run="20300103T000000.000000Z")
        after = self.books()
        self.assertEqual(books[old], after[old])
        self.assertIn("次版の値", after["report_222222222222"].decode())
        with self.assertRaisesRegex(ValueError, "上書き"):
            self.record(spec_rev="222222222222")
        self.assertEqual(self.books(), after)

    def test_inconsistent_snapshot_stops_before_writing(self):
        original = self.books()
        file = self.docs / "report_snapshot.json"
        snapshot = json.loads(file.read_bytes())
        snapshot["scope"]["run"] = "other-run"
        file.write_text(json.dumps(snapshot), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "実行回が不一致"):
            self.record(spec_rev="444444444444")
        self.assertEqual(self.books(), original)

    def test_missing_archive_does_not_silently_disappear_from_index(self):
        index = self.docs / "report.md"
        broken = index.read_text(encoding="utf-8").replace(":hidden:\n", ":hidden:\n\nreport_000000000000\n")
        index.write_text(broken, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "目次と報告書"):
            self.record(spec_rev="555555555555")
        self.assertEqual(index.read_text(encoding="utf-8"), broken)
