"""実際に生成したHTMLで観点表と項目表の一致と不一致を確認する。"""

from pathlib import Path
import re
import shutil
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

    def patch_page(self, change, *, page=None):
        page = self.page if page is None else page
        original = page.read_text(encoding="utf-8")
        self.addCleanup(page.write_text, original, encoding="utf-8")
        changed = change(original)
        self.assertNotEqual(changed, original)
        page.write_text(changed, encoding="utf-8")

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

    def test_missing_mark(self):
        self.patch_review_table("review-matrix", lambda table: table.replace("○", "", 1))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 観点表 行 BOM", result.stderr)
        self.assertIn("期待 ['BOM', 'なし', '○', '', '○', '',", result.stderr)
        self.assertIn("表示 ['BOM', 'なし', '', '', '○', '',", result.stderr)

    def test_moved_mark_with_same_count(self):
        def move_mark(table):
            pattern = r'(<td\b[^>]*>\s*(?:<p>)?)○((?:</p>)?\s*</td>\s*<td\b[^>]*>).*?(</td>)'
            return re.sub(pattern, r"\g<1>\g<2><p>○</p>\g<3>", table, count=1, flags=re.DOTALL)

        self.patch_review_table("review-matrix", move_mark)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("表示 ['BOM', 'なし', '', '○', '○', '',", result.stderr)

    def test_omission_note_mismatch(self):
        def change_note(html):
            return re.sub(
                r'(<table\b[^>]*\breview-matrix\b[^>]*>.*?)行数超過は出力フォルダを作る前に判定します。',
                r"\g<1>誤った省略理由。",
                html, count=1, flags=re.DOTALL,
            )

        self.patch_page(change_note, page=self.output / "features" / "import.html")
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_IMPORT TV_LIMIT 観点表 行 1001", result.stderr)
        self.assertIn("誤った省略理由。", result.stderr)

    def test_common_value_repeated_in_item_table(self):
        self.patch_review_table(
            "review-items",
            lambda table: re.sub(r'(class="needs_csv_bom"[^>]*>\s*<p>)—', r"\g<1>なし", table, count=1),
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 項目表 No. U2-01 共通値の再掲 BOM", result.stderr)

    def test_nondefault_value_hidden_in_item_table(self):
        self.patch_review_table(
            "review-items",
            lambda table: re.sub(r'(class="needs_csv_bom"[^>]*>\s*<p>)あり', r"\g<1>—", table, count=1),
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 項目表 No. U2-02", result.stderr)
        self.assertIn("表示 ['U2-02', 'なし', '3列'", result.stderr)

    def test_case_number_change_only_in_observation_table(self):
        self.patch_review_table("review-matrix", lambda table: table.replace("U2-01", "U2-99", 1))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 観点表 見出しが不一致", result.stderr)
        self.assertIn("No. U2-99 の出現数が不一致。観点表 1、項目表 0", result.stderr)

    def test_observation_rowspan_mismatch(self):
        self.patch_review_table(
            "review-matrix", lambda table: table.replace('rowspan="2"', 'rowspan="3"', 1),
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("UT_CSV TV_DOMAIN 観点表 セルの結合が不一致", result.stderr)

    def test_unselected_value_remains_in_observation_table(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            ignore = shutil.ignore_patterns("__pycache__", "_build", "output")
            for folder in ("docs", "tool"):
                shutil.copytree(ROOT / folder, work / folder, ignore=ignore)
            for file, prefix in (("items.md", "TC"), ("results.md", "UR")):
                path = work / "docs" / file
                source = path.read_text(encoding="utf-8")
                for suffix in ("COL_VALID", "COL_BOM_MISSING"):
                    marker = f":id: {prefix}_{suffix}\n"
                    start = source.rindex("```{", 0, source.index(marker))
                    end = source.index("\n```", source.index(marker)) + 4
                    source = source[:start] + source[end:]
                path.write_text(source, encoding="utf-8")
            subprocess.run(
                [sys.executable, "-m", "sphinx", "-q", "-W", "-b", "html", "docs", "out"],
                cwd=work, check=True,
            )
            # 項目の削除後も BOM の「あり」は残り、対応する交点はすべて空欄になる。
            sys.path.insert(0, str(ROOT / "docs"))
            self.addCleanup(sys.path.remove, str(ROOT / "docs"))
            from check_tables import NeedTables, check_tables
            output = work / "out"
            parser = NeedTables()
            parser.feed((output / "features" / "csv.html").read_text(encoding="utf-8"))
            observation, _ = parser.tables
            self.assertEqual([text for text, *_ in observation.headings[0]],
                             ["観点", "値", "U2-01", "U2-03", "補足"])
            self.assertIn(["あり", "", ""], [row[:-1] for row in observation.rows])
            self.assertEqual(list(check_tables(output)), [])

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
