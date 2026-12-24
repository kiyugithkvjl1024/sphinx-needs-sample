"""ビルド済みHTMLの観点表と項目表を needs.json の項目と照合する。"""

import argparse
from collections import Counter
from html.parser import HTMLParser
from itertools import zip_longest
import json
from pathlib import Path
import sys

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


def compare_table(label, table, columns, expected):
    if not table or table[0] != columns:
        actual = table[0] if table else []
        yield f"{label} 列が不一致。期待 {columns!r}、表示 {actual!r}"
    for wanted, actual in zip_longest(expected, table[1:]):
        if wanted != actual:
            row = wanted or actual
            yield f"{label} No. {row[0] if row else '不明'}。期待 {wanted!r}、表示 {actual!r}"


def check_feature(html, cases, sid, feature):
    parser = NeedTables()
    parser.feed(html)
    parser.close()
    sections = feature.sections
    if len(parser.tables) != len(sections) + 1:
        yield f"{sid} 表の数が不一致。期待 {len(sections) + 1}、表示 {len(parser.tables)}"
        return

    *observation_tables, item_table = parser.tables
    numbers = []
    for (vid, section), table in zip(sections.items(), observation_tables, strict=True):
        label = f"{sid} {vid} 観点表"
        if section.choices() not in html:
            yield f"{label} 観点の選択肢が見つかりません。期待 {section.choices()}"
        yield from compare_table(
            label,
            table,
            ["No.", *(AXES[key][0] for key in section.axes)],
            [[item["case_no"], *(item[key] for key in section.axes)]
             for item in cases if item["covers"] == [vid]],
        )
        numbers.extend(row[0] for row in table[1:] if row)

    yield from compare_table(
        f"{sid} 項目表",
        item_table,
        ["No.", "入力・テスト条件", "期待値"],
        [[item["case_no"], item["stimulus"], item["expected"]] for item in cases],
    )
    observations = Counter(numbers)
    items = Counter(row[0] for row in item_table[1:] if row)
    for number in sorted(observations.keys() | items.keys()):
        if observations[number] != 1 or items[number] != 1:
            yield (f"{sid} No. {number} の出現数が不一致。"
                   f"観点表 {observations[number]}、項目表 {items[number]}、期待 各1")


def check_tables(output):
    data = json.loads((output / "needs.json").read_bytes())
    rows = data["versions"][data["current_version"]]["needs"]
    for features in PLAN.values():
        for sid, feature in features.items():
            if sid not in rows:
                yield f"{sid} needs.json に機能がありません"
                continue
            page = output / (rows[sid]["docname"] + ".html")
            try:
                html = page.read_text(encoding="utf-8")
            except (OSError, UnicodeError) as exc:
                yield f"{sid} HTMLを読み取れません。{exc}"
                continue
            cases = sorted(
                (item for item in rows.values()
                 if item["type"] == "test" and item["checks"] == [sid]),
                key=lambda item: item["case_no"],
            )
            yield from check_feature(html, cases, sid, feature)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="HTMLとneeds.jsonが入ったビルド出力先")
    args = parser.parse_args()
    try:
        errors = list(check_tables(args.output))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors = [f"ビルド成果物の読み取りに失敗しました。{exc}"]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("観点表・項目表の照合 OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
