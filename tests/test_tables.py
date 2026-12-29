"""実際に生成したHTMLで観点表と項目表の一致と不一致を確認する。"""

from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DetailsTables(HTMLParser):
    """表の先祖に折り畳みがあるかを調べる。"""

    def __init__(self, html):
        super().__init__()
        self.depth = 0
        self.tables = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "details":
            self.depth += 1
        if tag == "table":
            attributes = dict(attrs)
            self.tables.append((attributes.get("class", "").split(), self.depth))

    def handle_endtag(self, tag):
        if tag == "details":
            self.depth -= 1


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
        cls.page = cls.output / "features" / "model.html"
        data = json.loads((cls.output / "needs.json").read_bytes())
        cls.needs = data["versions"][data["current_version"]]["needs"]
        cls.report_doc = cls.needs["ER_ADD"]["docname"]

    def run_check(self):
        return subprocess.run(
            [sys.executable, "docs/check_tables.py", self.output],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        )

    def patch_page(self, change):
        page = self.page
        original = page.read_text(encoding="utf-8")
        self.addCleanup(page.write_text, original, encoding="utf-8")
        changed = change(original)
        self.assertNotEqual(changed, original)
        page.write_text(changed, encoding="utf-8")

    def test_both_views_use_the_same_cases(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("観点表・項目表の照合 OK", result.stdout)

    def test_top_level_toc_lists_test_specifications_and_cases(self):
        html = (self.output / "index.html").read_text(encoding="utf-8")
        self.assertIn("四則演算モデル生成ツールのテスト仕様書", html)
        chapters = set(re.findall(r'<li class="toctree-l1"><a[^>]+href="([^"]+)"', html))
        self.assertEqual(chapters, {
            "features/parse.html", "features/blocks.html", "features/engine.html",
            "features/input.html", "features/model.html", "features/run.html",
            "features/session.html", "items.html",
        })
        for doc, heading in (
            ("requirements", "四則演算モデル生成ツールの要求仕様書"),
            ("spec", "四則演算モデル生成ツールの仕様書"),
            ("design", "四則演算モデル生成ツールの設計書"),
            ("implementation", "四則演算モデル生成ツールの実装対応表"),
            ("coverage", "トレーサビリティと網羅性"),
            ("report", "四則演算モデル生成ツールのテスト報告書一覧"),
        ):
            with self.subTest(doc=doc):
                self.assertIn(f'href="{doc}.html"', html)
                page = (self.output / f"{doc}.html").read_text(encoding="utf-8")
                self.assertRegex(page, rf"<h1>{heading}(?:<|$)")
                self.assertIn('href="index.html"', page)

    def test_feature_overviews_link_to_target_requirements_once(self):
        for spec in self.needs.values():
            if spec["type"] not in ("unit_spec", "external_spec"):
                continue
            with self.subTest(spec=spec["id"]):
                page = (self.output / f"{spec['docname']}.html").read_text(encoding="utf-8")
                overview = page.split("<h2>", 1)[0]
                links = re.findall(r'href="\.\./requirements\.html#(REQ_\w+)"', overview)
                self.assertCountEqual(links, spec["targets"])

    def test_report_contains_a_table_pair_for_each_viewpoint(self):
        report = (self.output / f"{self.report_doc}.html").read_text(encoding="utf-8")
        tables = DetailsTables(report).tables
        for role in ("review-matrix", "report-items"):
            depths = [depth for classes, depth in tables if role in classes]
            self.assertEqual(len(depths), 18, role)
            self.assertTrue(all(depth >= 2 for depth in depths), role)

    def test_numbered_headings_restart_for_each_document(self):
        for doc, expected in (
            ("features/input", [("2", "1. "), ("2", "2. ")]),
            (self.report_doc, [("2", "1. "), ("2", "2. "), ("2", "3. "), ("3", "3.1. ")]),
        ):
            with self.subTest(doc=doc):
                html = (self.output / f"{doc}.html").read_text(encoding="utf-8")
                self.assertNotIn('class="section-number"', re.search(r"<h1>.*?</h1>", html, re.S)[0])
                numbers = re.findall(r'<h([2-6])><span class="section-number">([^<]+)</span>', html)
                self.assertEqual(numbers[:len(expected)], expected)

    def test_heading_numbers_match_sidebar_toc_and_disclosure(self):
        page = (self.output / "features" / "input.html").read_text(encoding="utf-8")
        heading = re.search(
            r'<h2><span class="section-number">1\. </span>数字入力<a\b[^>]*href="(#[^"]+)"',
            page,
        )
        self.assertIsNotNone(heading)
        target = heading[1]
        sidebar = page.partition('<nav data-toggle="wy-nav-shift"')[2].partition("</nav>")[0]
        self.assertIn(f'href="{target}">1. 数字入力</a>', sidebar)
        index = (self.output / "index.html").read_text(encoding="utf-8")
        toc = index.partition('<div class="toctree-wrapper')[2]
        self.assertIn(f'href="features/input.html{target}">1. 数字入力</a>', toc)
        for title in ("1. 数字入力", "1.1. 観点定義", "1.2. 観点表", "1.3. 項目表"):
            with self.subTest(title=title):
                self.assertIn(f'<span class="sd-summary-text">{title}</span>', page)

    def test_report_has_short_result_disclosure_headings(self):
        report = (self.output / f"{self.report_doc}.html").read_text(encoding="utf-8")
        self.assertRegex(
            report, r'<summary\b[^>]*>\s*<span class="sd-summary-text">合格｜U3-06</span>',
        )

    def test_report_result_columns_match_the_execution_record(self):
        self.page = self.output / f"{self.report_doc}.html"
        for role, replacement in (
            ("report_verdict", "不合格"),
            ("report_exclusion_reason", "存在しない理由"),
            ("report_tool_ver", "異なる版"),
        ):
            with self.subTest(role=role):
                def change_value(html):
                    pattern = rf'(<td\b[^>]*class="{role}"[^>]*>\s*<p>).*?(</p>\s*</td>)'
                    return re.sub(pattern, rf"\g<1>{replacement}\g<2>", html, count=1, flags=re.DOTALL)

                original = self.page.read_text(encoding="utf-8")
                self.patch_page(change_value)
                try:
                    result = self.run_check()
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn(f"{self.report_doc} UT_PARSE TV_LIMIT 項目表 No. U1-01", result.stderr)
                    self.assertIn(replacement, result.stderr)
                finally:
                    self.page.write_text(original, encoding="utf-8")

    def test_review_tables_inside_each_section(self):
        for page in (self.output / "features").glob("*.html"):
            with self.subTest(page=page.name):
                tables = DetailsTables(page.read_text(encoding="utf-8")).tables
                views = [depth for classes, depth in tables if "needs_type_test_view" in classes]
                self.assertTrue(views)
                self.assertTrue(all(depth > 0 for depth in views))
                for role in ("review-matrix", "review-items"):
                    self.assertEqual([depth for classes, depth in tables if role in classes],
                                     [2] * len(views), role)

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
        self.assertIn("TS_MODEL TV_MODEL 観点表 行 演算", result.stderr)
        self.assertIn("期待 ['演算', '加算', '○', '', '', '', '',", result.stderr)
        self.assertIn("表示 ['演算', '加算', '', '', '', '', '',", result.stderr)

    def test_moved_mark_with_same_count(self):
        def move_mark(table):
            pattern = r'(<td\b[^>]*>\s*(?:<p>)?)○((?:</p>)?\s*</td>\s*<td\b[^>]*>).*?(</td>)'
            return re.sub(pattern, r"\g<1>\g<2><p>○</p>\g<3>", table, count=1, flags=re.DOTALL)

        self.patch_review_table("review-matrix", move_mark)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("表示 ['演算', '加算', '', '○', '', '', '',", result.stderr)

    def test_omission_note_mismatch(self):
        self.patch_review_table(
            "review-matrix",
            lambda table: table.replace(
                "除算以外は右辺2でブロック種別を判別できる。",
                "誤った省略理由。",
                1,
            ),
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 観点表 行 演算", result.stderr)
        self.assertIn("誤った省略理由。", result.stderr)

    def test_common_value_repeated_in_item_table(self):
        self.patch_review_table(
            "review-items",
            lambda table: re.sub(r'(class="needs_operator_name"[^>]*>\s*<p>)—', r"\g<1>加算", table, count=1),
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表 No. E2-01 共通値の再掲 演算", result.stderr)

    def test_nondefault_value_hidden_in_item_table(self):
        self.patch_review_table(
            "review-items",
            lambda table: re.sub(r'(class="needs_operator_name"[^>]*>\s*<p>)減算', r"\g<1>—", table, count=1),
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表 No. E2-02", result.stderr)
        self.assertIn("表示 ['E2-02', '加算', '2'", result.stderr)

    def test_case_number_change_only_in_observation_table(self):
        self.patch_review_table("review-matrix", lambda table: table.replace("E2-01", "E2-99", 1))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 観点表 見出しが不一致", result.stderr)
        self.assertIn("No. E2-99 の出現数が不一致。観点表 1、項目表 0", result.stderr)

    def test_observation_rowspan_mismatch(self):
        self.patch_review_table(
            "review-matrix", lambda table: table.replace('rowspan="2"', 'rowspan="3"', 1),
        )
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 観点表 セルの結合が不一致", result.stderr)

    def test_unselected_value_remains_in_observation_table(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            ignore = shutil.ignore_patterns("__pycache__", "_build", "output")
            for folder in ("docs", "tool"):
                shutil.copytree(ROOT / folder, work / folder, ignore=ignore)
            for file, need_id in (("items.md", "TC_DIV_ONE"), (f"{self.report_doc}.md", "ER_DIV_ONE")):
                path = work / "docs" / file
                source = path.read_text(encoding="utf-8")
                marker = f":id: {need_id}\n"
                start = source.rindex("```{", 0, source.index(marker))
                end = source.index("\n```", source.index(marker)) + 4
                source = source[:start] + source[end:]
                path.write_text(source, encoding="utf-8")
            subprocess.run(
                [sys.executable, "-m", "sphinx", "-q", "-W", "-b", "html", "docs", "out"],
                cwd=work, check=True,
            )
            # 項目の削除後も右辺「1」は残り、対応する交点はすべて空欄になる。
            sys.path.insert(0, str(ROOT / "docs"))
            self.addCleanup(sys.path.remove, str(ROOT / "docs"))
            from check_tables import NeedTables, check_tables
            output = work / "out"
            parser = NeedTables()
            parser.feed((output / "features" / "model.html").read_text(encoding="utf-8"))
            observation, _ = parser.tables
            self.assertEqual([text for text, *_ in observation.headings[0]],
                             ["観点", "値", "E2-01", "E2-02", "E2-03", "E2-04", "補足"])
            self.assertIn(["1", "", "", "", ""], [row[:-1] for row in observation.rows])
            self.assertEqual(list(check_tables(output)), [])

    def test_case_number_change_only_in_item_table(self):
        def change_item_number(table):
            return re.sub(r"(?<=>)(\s*)E2-01(\s*)(?=<)", r"\g<1>E2-99\g<2>", table, count=1)

        self.patch_review_table("review-items", change_item_number)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表 No. E2-01", result.stderr)
        self.assertIn("No. E2-99 の出現数が不一致。観点表 0、項目表 1", result.stderr)

    def test_group_header_span_mismatch(self):
        def change_colspan(table):
            return re.sub(r'(<th\b[^>]*\bcolspan=")2(")', r"\g<1>5\g<2>", table, count=1)

        self.patch_review_table("review-items", change_colspan)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表 見出しが不一致", result.stderr)
        self.assertIn("('入力・条件', '1', '5')", result.stderr)

    def test_expectations_header_span_mismatch(self):
        def change_colspan(table):
            return re.sub(r'(<th\b[^>]*\bcolspan=")2("[^>]*>\s*<p>期待値</p>)',
                          r"\g<1>1\g<2>", table, count=1)

        self.patch_review_table("review-items", change_colspan)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表 見出しが不一致", result.stderr)
        self.assertIn("('期待値', '1', '1')", result.stderr)

    def test_expectation_cell_mismatch(self):
        def change_block(table):
            pattern = r'(class="needs_exp_block"[^>]*>\s*<p>)[^<]+'
            return re.sub(pattern, r"\g<1>誤ったブロック種類", table, count=1)

        self.patch_review_table("review-items", change_block)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表 No. E2-01", result.stderr)
        self.assertIn("'Add'", result.stderr)
        self.assertIn("'誤ったブロック種類'", result.stderr)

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
        self.assertIn("TS_MODEL TV_MODEL 観点表 表の配置が不一致", result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表 表の配置が不一致", result.stderr)

    def test_two_pairs_in_one_section_fail_even_if_totals_match(self):
        self.page = self.output / "features/input.html"
        self.patch_page(lambda html: re.sub(
            r'</section>\s*<section [^>]+>', "", html, count=1,
        ))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_INPUT 各節に観点グループ・観点表・項目表が1組", result.stderr)
        self.assertNotIn("表の数が不一致", result.stderr)

    def test_edit_coverage_and_compact_columns(self):
        sys.path.insert(0, str(ROOT / "docs"))
        self.addCleanup(sys.path.remove, str(ROOT / "docs"))
        from check_tables import NeedTables
        parser = NeedTables()
        parser.feed((self.output / "features/input.html").read_text(encoding="utf-8"))
        covered = {}
        for stars, cases in zip(parser.tables[:8:2], parser.tables[1:8:2], strict=True):
            numbers = [name for name, *_ in stars.headings[0][2:-1]]
            self.assertEqual(numbers, [row[0] for row in cases.rows])
            self.assertTrue(any("起動回数　0回" in note for note in cases.notes))
            self.assertTrue(any("出力先欄　既定を維持" in note for note in cases.notes))
            columns = [name for name, *_ in cases.headings[1]]
            self.assertEqual(columns, ["操作列", "式表示"])
            if "tv-clear" in stars.classes:
                self.assertTrue(all(row[-1] == "空" for row in cases.rows))
            for row in stars.rows:
                if len(row) == len(numbers) + 3:
                    axis = row[0]
                value, *marks = row[-len(numbers)-2:-1]
                covered[axis, value] = {n for n, mark in zip(numbers, marks, strict=True) if mark == "○"}
        for key, number in zip("+-*÷", ("02", "12", "13", "14"), strict=True):
            self.assertEqual(covered["演算キー", key], {"E1-" + number})
        self.assertEqual(covered["数字入力", "同じ数字を連続"], {"E1-11"})
        self.assertEqual(covered["削除前の表示", "空"], {"E1-15"})
        self.assertEqual(covered["削除回数", "2回"], {"E1-17"})
        self.assertEqual(covered["クリア前の表示", "1文字"], {"E1-19"})
        self.assertEqual(covered["クリア回数", "2回"], {"E1-20"})

    def test_missing_common_observation(self):
        self.patch_page(lambda html: html.replace("規定の3本", "配線不明", 1))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("項目表前の注記が不一致", result.stderr)

    def test_selection_reason_follows_each_matrix(self):
        for page in (self.output / "features").glob("*.html"):
            with self.subTest(page=page.name):
                html = page.read_text(encoding="utf-8")
                self.assertNotIn("○ はその項目で確認する値", html)
                self.assertNotIn("項目 No. から詳細を開ける", html)
                sections = html.split("<h2>")[1:]
                self.assertTrue(sections)
                for section in sections:
                    heading = section.index("<strong>観点表</strong>")
                    table = section.index('<table class="NEEDS_TABLE review-matrix')
                    reason = section.index("<strong>選定理由</strong>")
                    items = section.index("<strong>項目表</strong>")
                    self.assertLess(heading, table)
                    self.assertLess(table, reason)
                    self.assertLess(reason, items)

    def test_selection_reason_before_observation_table_fails(self):
        pattern = (r'(<div[^>]*>\s*<table\b[^>]*\breview-matrix\b.*?</table>\s*</div>\s*)'
                   r'(<div[^>]*\btest-rationale\b[^>]*>.*?</div>\s*)')
        self.patch_page(lambda html: re.sub(pattern, r"\g<2>\g<1>", html, count=1, flags=re.DOTALL))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 観点表の直後・項目表見出しの直前の選定理由が不一致", result.stderr)

    def test_selection_reason_missing(self):
        pattern = r'<div[^>]*\btest-rationale\b[^>]*>.*?</div>'
        self.patch_page(lambda html: re.sub(pattern, "", html, count=1, flags=re.DOTALL))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 観点表の直後・項目表見出しの直前の選定理由が不一致", result.stderr)

    def test_selection_reason_text_mismatch(self):
        self.patch_page(lambda html: html.replace("<strong>選定理由</strong>", "<strong>確認方針</strong>", 1))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 観点表の直後・項目表見出しの直前の選定理由が不一致", result.stderr)

    def test_common_exception_stays_in_response_table(self):
        sys.path.insert(0, str(ROOT / "docs"))
        self.addCleanup(sys.path.remove, str(ROOT / "docs"))
        from check_tables import NeedTables

        parsed = NeedTables()
        parsed.feed((self.output / "features/engine.html").read_text(encoding="utf-8"))
        stars, cases = parsed.tables[:2]
        self.assertEqual(stars.notes, [])
        self.assertEqual(cases.headings[1][-1][0], "例外")
        self.assertEqual([row[-1] for row in cases.rows], ["StubError"] * 3)
        self.assertEqual(cases.notes, [
            "共通の条件　事前条件　既存モデルを配置",
            "共通の期待値　モデルファイル　既存モデルを保持　／　ログ末尾　error と理由コード",
        ])

    def test_condition_note_label_mismatch(self):
        self.patch_page(lambda html: html.replace("<strong>共通の条件</strong>", "<strong>共通の期待値</strong>", 1))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表前の注記が不一致", result.stderr)

    def test_notes_moved_after_item_table(self):
        pattern = r'(<p class="case-notes">.*?</p>\s*)(<p class="case-notes">.*?</p>\s*)(<div[^>]*>\s*<table\b[^>]*\breview-items\b.*?</table>\s*</div>)'
        self.patch_page(lambda html: re.sub(pattern, r"\g<3>\g<1>\g<2>", html, count=1, flags=re.DOTALL))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("共通の条件・期待値は項目表見出しと表の間に必要", result.stderr)

    def test_expected_column_group_required(self):
        self.patch_review_table("review-items", lambda table: table.replace("<p>期待値</p>", "<p>結果</p>", 1))
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("TS_MODEL TV_MODEL 項目表に期待値列が1列以上必要", result.stderr)

    def test_parse_and_preview_expectations_remain_visible_in_compact_form(self):
        sys.path.insert(0, str(ROOT / "docs"))
        self.addCleanup(sys.path.remove, str(ROOT / "docs"))
        from check_tables import NeedTables
        from viewpoints import item_columns

        parsed = NeedTables()
        parsed.feed((self.output / "features/parse.html").read_text(encoding="utf-8"))
        _, cases, _, zero, _, syntax = parsed.tables
        self.assertEqual([name for name, *_ in cases.headings[1]], ["入力式", "戻り値／例外"])
        self.assertIn(["U1-01", "0+0", "(0, +, 0)"], cases.rows)
        self.assertIn(["U1-06", "8/00", "DivisionByZero"], zero.rows)
        self.assertEqual([name for name, *_ in syntax.headings[1]], ["入力式", "戻り値／例外"])
        self.assertTrue(all(row[-1] == "InvalidExpression" for row in syntax.rows))

        model = NeedTables()
        model.feed(self.page.read_text(encoding="utf-8"))
        _, cases = model.tables
        self.assertNotIn("画面の OP", [name for name, *_ in cases.headings[1]])
        self.assertTrue(any("プレビュー OP　保存した OP と一致" in note for note in cases.notes))
        expectations = {"exp_values": "8・2", "exp_wires": "規定の3本", "exp_layout": "規定位置"}
        first = {**expectations, "exp_block": "Add", "exp_preview": "Add"}
        second = {**expectations, "exp_block": "Divide", "exp_preview": "Multiply"}
        self.assertIn("exp_preview", item_columns("TS_MODEL", [first, second]))
