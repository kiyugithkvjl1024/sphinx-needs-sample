"""ビルド済みHTMLの観点表と項目表を needs.json の項目と照合する。"""

import argparse
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from itertools import zip_longest
import json
from pathlib import Path
import sys

from case_defaults import DEFAULTS
from viewpoints import KEY_LEGENDS, LABELS, condition_notes, expectation_notes, item_columns, item_value, matrix_groups
from matrix import AXES, EXPECTATIONS, PLAN
from rationale import DECISIONS, Decision, omission_review, row_note


@dataclass
class Table:
    classes: set[str] = field(default_factory=set)
    notes: list[str] = field(default_factory=list)
    headings: list[list[tuple[str, str, str]]] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)
    body_spans: list[list[tuple[str, str]]] = field(default_factory=list)


class NeedTables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.sections = []
        self.section_stack = []
        self.table = None
        self.in_head = False
        self.cell = None
        self.span = None
        self.paragraph = None
        self.is_note = False
        self.rationale_depth = 0
        self.rationale = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        classes = set(attributes.get("class", "").split())
        if tag == "section":
            self.section_stack.append([])
            self.sections.append(self.section_stack[-1])
        if tag == "div" and self.section_stack:
            if self.rationale_depth:
                self.rationale_depth += 1
            elif "test-rationale" in classes:
                self.rationale_depth = 1
                self.rationale = []
        if tag == "table" and self.section_stack:
            section = self.section_stack[-1]
            if "needs_type_test_view" in classes:
                section.append(attributes.get("id"))
            for role in ("review-matrix", "review-items"):
                if role in classes:
                    section.append(role)
        if tag == "p" and self.section_stack and self.table is None:
            self.is_note = "case-notes" in classes
            self.paragraph = []
        if tag == "table" and attributes.get("id", "").startswith("needtable-"):
            self.table = Table(set(attributes.get("class", "").split()))
            if "review-items" in classes and self.section_stack:
                section = self.section_stack[-1]
                if "項目表" in section:
                    start = len(section) - section[::-1].index("項目表")
                    self.table.notes = [
                        entry[1] for entry in section[start:-1]
                        if isinstance(entry, tuple) and entry[0] == "注記"
                    ]
            self.tables.append(self.table)
        if self.table is None:
            return
        if tag == "thead":
            self.in_head = True
        if tag == "tr":
            (self.table.headings if self.in_head else self.table.rows).append([])
            if not self.in_head:
                self.table.body_spans.append([])
        if tag in ("th", "td"):
            self.cell = []
            self.span = attributes.get("rowspan", "1"), attributes.get("colspan", "1")

    def handle_data(self, data):
        if self.paragraph is not None:
            self.paragraph.append(data)
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "div" and self.rationale_depth:
            self.rationale_depth -= 1
            if not self.rationale_depth:
                self.section_stack[-1].append(("選定理由", self.rationale))
        if tag == "section" and self.section_stack:
            self.section_stack.pop()
        if tag == "p" and self.paragraph is not None:
            content = "".join(self.paragraph).strip()
            section = self.section_stack[-1]
            if self.is_note:
                section.append(("注記", content))
            elif self.rationale_depth:
                self.rationale.append(content)
            elif content == "項目表":
                section.append(content)
            elif content and "review-matrix" in section and "項目表" not in section:
                section.append(("段落", content))
            self.paragraph = None
        if self.table is None:
            return
        if tag in ("th", "td") and self.cell is not None:
            content = "".join(self.cell).strip()
            if self.in_head:
                self.table.headings[-1].append((content, *self.span))
            else:
                self.table.rows[-1].append(content)
                self.table.body_spans[-1].append(self.span)
            self.cell = None
        if tag == "thead":
            self.in_head = False
        if tag == "table":
            self.table = None


def header(text, *, rows=1, cols=1):
    return text, str(rows), str(cols)


def compare_table(label, table, role, headings, expected, *, body_spans=None):
    if role not in table.classes:
        yield f"{label} 表の配置が不一致。期待するクラス {role}"
    if table.headings != headings:
        yield f"{label} 見出しが不一致。期待 {headings!r}、表示 {table.headings!r}"
    if body_spans is not None and table.body_spans != body_spans:
        yield f"{label} セルの結合が不一致。期待 {body_spans!r}、表示 {table.body_spans!r}"
    for wanted, actual in zip_longest(expected, table.rows):
        if wanted != actual:
            row = wanted or actual
            kind = "行" if role == "review-matrix" else "No."
            yield f"{label} {kind} {row[0] if row else '不明'}。期待 {wanted!r}、表示 {actual!r}"


def expected_observations(vid, section, group):
    """項目がなくても計画の値を残し、項目ごとに一致する値の交点を確認する。"""
    rows, spans = [], []
    for axis, values in matrix_groups(vid, section, group).items():
        for number, (value, selected) in enumerate(values.items()):
            label = [axis] if number == 0 else []
            marks = ["○" if mark else "" for mark in selected]
            rows.append([*label, value, *marks, row_note(vid, axis, value)])
            span = [(str(len(values)), "1")] if label else []
            spans.append(span + [("1", "1")] * (2 + len(group)))
    return rows, spans


def restore_conditions(label, rows, axes):
    """表の省略記号を展開し、共通値の再掲も報告する。"""
    restored = []
    errors = []
    for row in rows:
        fields = row.copy()
        for index, axis in enumerate(axes, start=1):
            if index >= len(row) or axis not in DEFAULTS:
                continue
            if row[index] == "—":
                fields[index] = DEFAULTS[axis]
            elif row[index] == DEFAULTS[axis]:
                errors.append(f"{label} No. {row[0]} 共通値の再掲 {AXES[axis][0]}")
        restored.append(fields)
    return restored, errors


def expected_notes(sid, vid, axes, items):
    conditions = list(condition_notes(sid, items))
    if any(item[key] == DEFAULTS.get(key) for item in items for key in axes):
        conditions.append("— は共通設定と同じ")
    if legend := KEY_LEGENDS.get(vid):
        conditions.append(legend)
    return [
        label + "　" + "　／　".join(entries)
        for label, entries in [
            ("共通の条件", conditions),
            ("共通の期待値", list(expectation_notes(sid, items))),
        ]
        if entries
    ]


def check_feature(html, cases, sid, feature):
    parser = NeedTables()
    parser.feed(html)
    parser.close()
    sections = feature.sections
    tables = parser.tables
    # ページ全体で表の総数が正しくても、別の節に移動した表は受け入れない。
    layout = [section for section in parser.sections if section]
    structure = [[entry for entry in section if isinstance(entry, str)] for section in layout]
    expected_structure = [[vid, "review-matrix", "項目表", "review-items"] for vid in sections]
    if structure != expected_structure:
        yield f"{sid} 各節に観点グループ・観点表・項目表が1組ずつ必要である。表示 {layout}"
    for section in layout:
        positions = [
            index for index, entry in enumerate(section)
            if isinstance(entry, tuple) and entry[0] == "注記"
        ]
        if positions and ("項目表" not in section or "review-items" not in section or not all(
            section.index("項目表") < index < section.index("review-items") for index in positions
        )):
            yield f"{sid} 共通の条件・期待値は項目表見出しと表の間に必要である。表示 {section}"
    if structure == expected_structure:
        for (vid, planned), section in zip(sections.items(), layout, strict=True):
            decision = DECISIONS.get(vid, Decision())
            _, _, issues = omission_review(vid, planned, decision)
            paragraphs = [f"選定理由　{decision.why.strip()}"] if decision.why.strip() else []
            paragraphs.extend(f"要確認　{issue}" for issue in issues)
            reason = [("選定理由", paragraphs)] if paragraphs else []
            start = section.index("review-matrix") + 1
            end = section.index("項目表")
            actual = [entry for entry in section if isinstance(entry, tuple) and entry[0] == "選定理由"]
            if actual != reason or section[start:end] != reason:
                yield (f"{sid} {vid} 観点表の直後・項目表見出しの直前の選定理由が不一致。"
                       f"期待 {reason!r}、表示 {actual!r}")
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
        yield from check_pair(sid, vid, section, cases, observation, item_table)


def check_pair(sid, vid, section, cases, observation, item_table, *, report_values=None, docname=None):
    label = f"{sid} {vid}" if docname is None else f"{docname} {sid} {vid}"
    axes = section.axes
    axis_headers = [header(AXES[key][0]) for key in axes]
    group = [item for item in cases if item["covers"] == [vid]]
    observation_rows, spans = expected_observations(vid, section, group)
    expectations = item_columns(sid, group)
    expectation_headers = [header(LABELS.get(k) or EXPECTATIONS[sid][k]) for k in expectations]
    wanted_notes = expected_notes(sid, vid, axes, group)
    if item_table.notes != wanted_notes:
        yield f"{label} 項目表前の注記が不一致。期待 {wanted_notes!r}、表示 {item_table.notes!r}"
    expected_items = [
        [item["case_no"], *(item[key] for key in axes),
         *(item_value(item, key) for key in expectations)]
        for item in group
    ]
    yield from compare_table(
        f"{label} 観点表", observation, "review-matrix",
        [[header("観点"), header("値"), *(header(item["case_no"]) for item in group), header("補足")]],
        observation_rows, body_spans=spans,
    )
    restored, errors = restore_conditions(f"{label} 項目表", item_table.rows, axes)
    yield from errors
    item_table.rows = restored
    groups = [header("No.", rows=2), header("入力・条件", cols=len(axes))]
    if not expectations or not any(
        title == "期待値" and columns.isdecimal() and int(columns) > 0
        for title, _, columns in (item_table.headings[0] if item_table.headings else [])
    ):
        yield f"{label} 項目表に期待値列が1列以上必要である"
    groups.append(header("期待値", cols=len(expectations)))
    headings = [*axis_headers, *expectation_headers]
    item_role = "review-items"
    if report_values is not None:
        item_role = "report-items"
        groups.append(header("実行結果", cols=3))
        headings.extend(map(header, ("結果", "対象外の理由", "テスト対象の版（Ver）")))
        for row, item in zip(expected_items, group, strict=True):
            row.extend(report_values[item["id"]])
    yield from compare_table(
        f"{label} 項目表", item_table, item_role,
        [groups, headings],
        expected_items,
    )
    columns = observation.headings[0][2:-1] if observation.headings else []
    observations = Counter(column[0] for column in columns)
    items = Counter(row[0] for row in item_table.rows if row)
    for number in sorted(observations.keys() | items.keys()):
        if observations[number] != 1 or items[number] != 1:
            yield (f"{label} No. {number} の出現数が不一致。"
                   f"観点表 {observations[number]}、項目表 {items[number]}、期待 各1")


def check_report(output, rows, features):
    result_types = {"unit_result", "external_result"}
    records = [node for node in rows.values() if node["type"] in result_types]
    docnames = {record["docname"] for record in records}
    if len(docnames) != 1:
        yield "現行の実行結果レコードは1冊のテスト報告書に必要である"
        return
    docname, = docnames
    parser = NeedTables()
    parser.feed((output / f"{docname}.html").read_text(encoding="utf-8"))
    parser.close()
    tables = [table for table in parser.tables if table.classes & {"review-matrix", "report-items"}]
    sections = [
        (sid, vid, section, cases)
        for sid, feature, cases in sorted(features, key=lambda entry: (entry[1].kind != "unit_spec", entry[1].prefix))
        for vid, section in feature.sections.items() if any(item["covers"] == [vid] for item in cases)
    ]
    if len(tables) != 2 * len(sections):
        yield f"{docname} 観点表・項目表の数が不一致。期待 {2 * len(sections)}、表示 {len(tables)}"
        return

    labels = {"passed": "合格", "failed": "不合格", "error": "実行エラー", "skipped": "未実施"}
    waivers = {}
    for node in rows.values():
        if node["type"] == "waiver" and node["approval"].startswith("承認済み") and node["reason"]:
            for target in node["waives"]:
                waivers.setdefault(target, []).append(node["reason"])
    by_item = {cid: record for record in records for cid in record["records"]}
    values = {}
    for _, _, _, cases in sections:
        for item in cases:
            cid = item["id"]
            record = by_item.get(cid)
            reasons = waivers.get(cid, [])
            reason = " / ".join(reasons)
            if record and record["verdict"] != "skipped":
                values[cid] = labels[record["verdict"]], "—", record["tool_ver"]
            else:
                values[cid] = ("対象外" if reason else "未実施", reason or "—",
                               record["tool_ver"] if record else "—")

    for (sid, vid, section, cases), observation, item_table in zip(
        sections, tables[::2], tables[1::2], strict=True,
    ):
        if vid.lower().replace("_", "-") not in observation.classes:
            yield f"{docname} {sid} {vid} の観点表が正しい位置にありません"
        yield from check_pair(sid, vid, section, cases, observation, item_table,
                              report_values=values, docname=docname)


def check_tables(output):
    data = json.loads((output / "needs.json").read_bytes())
    rows = data["versions"][data["current_version"]]["needs"]
    present = []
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
            present.append((sid, feature, cases))
    yield from check_report(output, rows, present)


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
