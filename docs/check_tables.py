"""ビルド済みHTMLの観点表と項目表を needs.json の項目と照合する。"""

import argparse
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from itertools import zip_longest
import json
from pathlib import Path
import sys

from matrix import AXES, EXPECTATIONS, PLAN


@dataclass
class Table:
    classes: set[str] = field(default_factory=set)
    headings: list[list[tuple[str, str, str]]] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)


class NeedTables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.table = None
        self.in_head = False
        self.cell = None
        self.span = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "table" and attributes.get("id", "").startswith("needtable-"):
            self.table = Table(set(attributes.get("class", "").split()))
            self.tables.append(self.table)
        if self.table is None:
            return
        if tag == "thead":
            self.in_head = True
        if tag == "tr":
            (self.table.headings if self.in_head else self.table.rows).append([])
        if tag in ("th", "td"):
            self.cell = []
            self.span = attributes.get("rowspan", "1"), attributes.get("colspan", "1")

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if self.table is None:
            return
        if tag in ("th", "td") and self.cell is not None:
            content = "".join(self.cell).strip()
            if self.in_head:
                self.table.headings[-1].append((content, *self.span))
            else:
                self.table.rows[-1].append(content)
            self.cell = None
        if tag == "thead":
            self.in_head = False
        if tag == "table":
            self.table = None


def header(text, *, rows=1, cols=1):
    return text, str(rows), str(cols)


def compare_table(label, table, role, headings, expected):
    if role not in table.classes:
        yield f"{label} 表の配置が不一致。期待するクラス {role}"
    if table.headings != headings:
        yield f"{label} 見出しが不一致。期待 {headings!r}、表示 {table.headings!r}"
    for wanted, actual in zip_longest(expected, table.rows):
        if wanted != actual:
            row = wanted or actual
            yield f"{label} No. {row[0] if row else '不明'}。期待 {wanted!r}、表示 {actual!r}"


def check_feature(html, cases, sid, feature):
    parser = NeedTables()
    parser.feed(html)
    parser.close()
    sections = feature.sections
    expectations = EXPECTATIONS[sid]
    expectation_headers = [header(title) for title in expectations.values()]
    tables = parser.tables
    if len(tables) != 2 * len(sections):
        yield f"{sid} 表の数が不一致。期待 {2 * len(sections)}、表示 {len(tables)}"
        return

    for item in cases:
        covers = item["covers"]
        if len(covers) != 1 or covers[0] not in sections:
            yield f"{sid} No. {item['case_no']} の観点グループが不正。表示 {covers!r}"

    for (vid, section), observation, item_table in zip(
        sections.items(), tables[::2], tables[1::2], strict=True,
    ):
        label = f"{sid} {vid}"
        if section.choices() not in html:
            yield f"{label} 観点の選択肢が見つかりません。期待 {section.choices()}"
        axes = section.axes
        axis_headers = [header(AXES[key][0]) for key in axes]
        group = [item for item in cases if item["covers"] == [vid]]
        matrix = [[item["case_no"], *(item[key] for key in axes)] for item in group]
        expected_items = [
            [*row, item["input_note"], *(item[key] for key in expectations)]
            for row, item in zip(matrix, group, strict=True)
        ]
        yield from compare_table(
            f"{label} 観点表", observation, "review-matrix",
            [[header("No."), *axis_headers]], matrix,
        )
        yield from compare_table(
            f"{label} 項目表", item_table, "review-items",
            [[header("No.", rows=2), header("入力・条件", cols=len(axes) + 1),
              header("期待値", cols=len(expectations))],
             [*axis_headers, header("補足"), *expectation_headers]],
            expected_items,
        )
        observations = Counter(row[0] for row in observation.rows if row)
        items = Counter(row[0] for row in item_table.rows if row)
        for number in sorted(observations.keys() | items.keys()):
            if observations[number] != 1 or items[number] != 1:
                yield (f"{label} No. {number} の出現数が不一致。"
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
