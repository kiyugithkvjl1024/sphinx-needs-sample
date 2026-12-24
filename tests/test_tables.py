"""実際に生成したHTMLで観点表と項目表の一致と不一致を確認する。"""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class FeatureTablesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.output = Path(directory.name)
        subprocess.run(
            [sys.executable, "-m", "sphinx", "-q", "-E", "-W", "-b", "html", "docs", cls.output],
            cwd=ROOT, check=True,
        )
        cls.page = cls.output / "features" / "csv.html"

    def run_check(self):
        return subprocess.run(
            [sys.executable, "docs/check_tables.py", self.output],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        )

    def patch_page(self, change):
        original = self.page.read_text(encoding="utf-8")
        self.addCleanup(self.page.write_text, original, encoding="utf-8")
        changed = change(original)
        self.assertNotEqual(changed, original)
        self.page.write_text(changed, encoding="utf-8")

    def test_both_views_use_the_same_cases(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("観点表・項目表の照合 OK", result.stdout)

    def test_swapped_observation_values_with_same_row_count(self):
        def swap(html):
            without_bom = 'class="needs_csv_bom"><p>なし'
            with_bom = 'class="needs_csv_bom"><p>あり'
            self.assertIn(without_bom, html)
            self.assertIn(with_bom, html)
            return (html.replace(without_bom, "TEMPORARY_BOM", 1)
                    .replace(with_bom, without_bom, 1)
                    .replace("TEMPORARY_BOM", with_bom, 1))

        self.patch_page(swap)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 観点表 No. U2-01", result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 観点表 No. U2-02", result.stderr)
        self.assertIn("期待 ['U2-01', 'なし', '3列']、表示 ['U2-01', 'あり', '3列']", result.stderr)

    def test_case_number_change_only_in_item_table(self):
        def change_item_number(html):
            cell = 'class="needs_case_no"><p>U2-01</p>'
            self.assertEqual(html.count(cell), 2)
            before, after = html.rsplit(cell, 1)
            return before + cell.replace("U2-01", "U2-99") + after

        self.patch_page(change_item_number)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV 項目表 No. U2-01", result.stderr)
        self.assertIn("No. U2-99 の出現数が不一致。観点表 0、項目表 1", result.stderr)
