"""機能の各観点表と末尾の項目表を、実際に生成したHTMLとJSONで突き合わせる。"""

from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs"))
from matrix import AXES, PLAN


class NeedTables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.active = False
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table" and dict(attrs).get("id", "").startswith("needtable-"):
            self.active = True
            self.tables.append([])
        if self.active:
            if tag == "tr":
                self.tables[-1].append([])
            if tag in ("th", "td"):
                self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "table":
            self.active = False
        if self.active and tag in ("th", "td"):
            self.tables[-1][-1].append("".join(self.cell).strip())
            self.cell = None


class FeatureTablesTest(unittest.TestCase):
    def test_both_views_use_the_same_cases(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            subprocess.run(
                [sys.executable, "-m", "sphinx", "-q", "-E", "-W", "-b", "html", "docs", out],
                cwd=ROOT, check=True,
            )
            data = json.loads((out / "needs.json").read_bytes())
            rows = data["versions"][data["current_version"]]["needs"]
            for features in PLAN.values():
                for sid, feature in features.items():
                    with self.subTest(sid=sid):
                        html = (out / (rows[sid]["docname"] + ".html")).read_text(encoding="utf-8")
                        parser = NeedTables()
                        parser.feed(html)
                        cases = sorted(
                            (n for n in rows.values() if n["type"] == "test" and n["checks"] == [sid]),
                            key=lambda n: n["case_no"],
                        )
                        *groups, items = parser.tables
                        numbers = []
                        for (vid, section), table in zip(feature.sections.items(), groups, strict=True):
                            self.assertIn(section.choices(), html)
                            self.assertEqual(table[0], ["No.", *(AXES[k][0] for k in section.axes)])
                            self.assertEqual(table[1:], [
                                [n["case_no"], *(n[k] for k in section.axes)]
                                for n in cases if n["covers"] == [vid]
                            ])
                            numbers.extend(row[0] for row in table[1:])
                        self.assertEqual(items[0], ["No.", "入力・テスト条件", "期待値"])
                        self.assertEqual(items[1:], [
                            [n["case_no"], n["stimulus"], n["expected"]] for n in cases
                        ])
                        self.assertCountEqual(numbers, [row[0] for row in items[1:]])
                        self.assertEqual(len(set(numbers)), len(numbers))
