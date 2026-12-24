"""実際に生成したHTMLで観点表と項目表の一致と不一致を確認する。"""

from pathlib import Path
import re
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

    def patch_review_table(self, role, change):
        def change_table(html):
            tables = list(re.finditer(r"<table\b[^>]*>.*?</table>", html, re.DOTALL))
            matching = [
                table for table in tables
                if re.search(rf'\bclass="[^"]*\b{role}\b[^"]*"', table[0].split(">", 1)[0])
            ]
            self.assertEqual(len(matching), 1)
            table = matching[0]
            return html[:table.start()] + change(table[0]) + html[table.end():]

        self.patch_page(change_table)

    def test_swapped_observation_values_with_same_row_count(self):
        def swap(table):
            def change_value(match):
                cell = match[0]
                return re.sub(r"(?<=>)\s*(なし|あり)(?=\s*<)",
                              lambda value: {"なし": "あり", "あり": "なし"}[value[1]], cell)

            return re.sub(r'<td\b[^>]*\bclass="[^"]*\bneeds_csv_bom\b[^"]*"[^>]*>.*?</td>',
                          change_value, table, count=2, flags=re.DOTALL)

        self.patch_review_table("review-matrix", swap)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 観点表 No. U2-01", result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 観点表 No. U2-02", result.stderr)
        self.assertIn("期待 ['U2-01', 'なし', '3列']、表示 ['U2-01', 'あり', '3列']", result.stderr)

    def test_case_number_change_only_in_item_table(self):
        def change_item_number(table):
            return re.sub(r"(?<=>)(\s*)U2-01(\s*)(?=<)", r"\g<1>U2-99\g<2>", table, count=1)

        self.patch_review_table("review-items", change_item_number)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 項目表 No. U2-01", result.stderr)
        self.assertIn("No. U2-99 の出現数が不一致。観点表 0、項目表 1", result.stderr)

    def test_group_header_span_mismatch(self):
        def change_colspan(table):
            return re.sub(r'(<th\b[^>]*\bcolspan=")3(")', r"\g<1>2\g<2>", table, count=1)

        self.patch_review_table("review-items", change_colspan)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 項目表 見出しが不一致", result.stderr)
        self.assertIn("('入力・条件', '1', '2')", result.stderr)

    def test_expectations_header_span_mismatch(self):
        def change_colspan(table):
            return re.sub(r'(<th\b[^>]*\bcolspan=")2("[^>]*>\s*<p>期待値</p>)',
                          r"\g<1>1\g<2>", table, count=1)

        self.patch_review_table("review-items", change_colspan)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 項目表 見出しが不一致", result.stderr)
        self.assertIn("('期待値', '1', '1')", result.stderr)

    def test_expectation_cell_mismatch(self):
        self.patch_review_table(
            "review-items", lambda table: table.replace("入力と一致（1件）", "入力と一致（2件）", 1),
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 項目表 No. U2-01", result.stderr)
        self.assertIn("'入力と一致（1件）'", result.stderr)
        self.assertIn("'入力と一致（2件）'", result.stderr)

    def test_item_table_out_of_order(self):
        def change_order(html):
            # 最初の観点表と項目表を入れ替える。
            pattern = (r'(<table\b[^>]*class="[^"]*\breview-matrix\b[^"]*"[^>]*>.*?</table>)'
                       r'(.*?)'
                       r'(<table\b[^>]*class="[^"]*\breview-items\b[^"]*"[^>]*>.*?</table>)')
            return re.sub(pattern, r"\g<3>\g<2>\g<1>", html, count=1, flags=re.DOTALL)

        self.patch_page(change_order)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 観点表 表の配置が不一致", result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 項目表 表の配置が不一致", result.stderr)
