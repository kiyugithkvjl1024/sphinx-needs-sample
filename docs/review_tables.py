"""節の設計理由を示し、同じテスト項目から星取り表と2段見出しの項目表を作る。"""

from docutils import nodes
from sphinx.errors import ExtensionError
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData
from sphinx_needs.directives.needtable import Needtable
from sphinx_needs.filter_common import process_filters

from case_defaults import DEFAULTS
from viewpoints import (
    matrix_groups,
    condition_notes,
    expectation_notes,
    item_columns,
    item_value,
    LABELS,
    KEY_LEGENDS,
)
from matrix import AXES, PLAN, EXPECTATIONS
from rationale import DECISIONS, PURPOSES, Decision, omission_review, row_note


SECTIONS = {
    f"matrix.select({sid},{vid})": (sid, vid, section)
    for features in PLAN.values() for sid, feature in features.items()
    for vid, section in feature.sections.items()
}


def design_notes(vid, section):
    decision = DECISIONS.get(vid, Decision())
    box = nodes.container(classes=["test-rationale"])
    if decision.why.strip():
        box += nodes.paragraph("", "", nodes.strong("", "選定理由"), nodes.Text("　" + decision.why))
    _, _, issues = omission_review(vid, section, decision)
    for message in issues:
        box += nodes.paragraph("", "要確認　" + message, classes=["decision-error"])
    return box


def cell(text, role):
    return nodes.entry("", nodes.paragraph("", text), classes=[role])


def star_table(table_id, vid, section, items):
    table = nodes.table(classes=["NEEDS_TABLE", "review-matrix", vid.lower().replace("_", "-")], ids=[table_id])
    group = nodes.tgroup(cols=3 + len(items))
    table += group
    for index in range(3 + len(items)):
        group += nodes.colspec(colwidth=1, stub=index == 0)

    headings = nodes.row("", cell("観点", "axis"), cell("値", "choice"))
    for item in items:
        link = nodes.reference("", item["case_no"], refid="case-" + item["id"], internal=True)
        headings += nodes.entry("", nodes.paragraph("", "", link), classes=["case-link"])
    headings += cell("補足", "row-note")
    group += nodes.thead("", headings)
    body = nodes.tbody()
    group += body

    # 節で予定した値を初出順に並べる。実際の項目から値を集めると空行が消える。
    for key, choices in matrix_groups(vid, section, items).items():
        for pos, (value, selected) in enumerate(choices.items()):
            row = nodes.row()
            if pos == 0:
                axis = cell(key, "axis")
                if len(choices) > 1:
                    axis["morerows"] = len(choices) - 1
                row += axis
                row["classes"].append("axis-start")
            row += cell(value, "choice")
            if not any(selected):
                row["classes"].append("uncovered")
            for match in selected:
                row += cell("○" if match else "", "selected" if match else "blank")
            row += cell(row_note(vid, key, value), "row-note")
            body += row
    return table


def item_table(app, docname, table_id, sid, section, items):
    inputs = list(section.axes)
    outputs = item_columns(sid, items)
    table = nodes.table(classes=["NEEDS_TABLE", "review-items"], ids=[table_id])
    group = nodes.tgroup(cols=1 + len(inputs) + len(outputs))
    table += group
    for _ in range(group["cols"]):
        group += nodes.colspec(colwidth=1)
    first = nodes.row("", nodes.entry("", nodes.paragraph("", "No."), morerows=1))
    second = nodes.row()
    for fields, title in ((inputs, "入力・条件"), (outputs, "期待値")):
        if not fields:
            continue
        first += nodes.entry("", nodes.paragraph("", title), morecols=len(fields) - 1)
        for key in fields:
            label = AXES[key][0] if key in inputs else LABELS.get(key) or EXPECTATIONS[sid][key]
            second += cell(label, "needs_" + key)
    group += nodes.thead("", first, second)
    body = nodes.tbody()
    group += body
    for item in items:
        row = nodes.row(ids=["case-" + item["id"]])
        link = make_refnode(app.builder, docname, item["docname"], item["id"],
                            nodes.Text(item["case_no"]), item["title"])
        row += nodes.entry("", nodes.paragraph("", "", link), classes=["needs_case_no"])
        for key in inputs + outputs:
            value = item_value(item, key)
            if key in inputs and DEFAULTS.get(key) == value:
                value = "—"
            row += cell(value, "needs_" + key)
        body += row
    return table


def note_paragraph(label, entries):
    """注記の観測点ごとに改行し、テキスト抽出時にも区切りを残す。"""
    paragraph = nodes.paragraph(classes=["case-notes"])
    paragraph += nodes.strong("", label)
    for index, entry in enumerate(entries):
        paragraph += nodes.inline("", "　／　" if index else "　", classes=["note-separator"])
        line = nodes.inline(classes=["note-entry"])
        if isinstance(entry, str):
            line += nodes.Text(entry)
        else:
            for child in entry:
                line += child
        paragraph += line
    return paragraph


def build_matrix_parts(table_id, vid, section, items):
    stars = star_table(table_id, vid, section, items)
    parts = [nodes.container("", stars, classes=["needstable_wrapper"])]
    # 選定理由は観点表の直後に置き、組み合わせを見たうえで値・構成の根拠を読めるようにする。
    reasons = design_notes(vid, section)
    if reasons.children:
        parts.append(reasons)
    return parts


def build_items_parts(app, docname, table_id, sid, vid, section, items):
    parts = [nodes.paragraph("", "", nodes.strong("", "項目表"))]
    if items:
        conditions = list(condition_notes(sid, items))
        if any(item[k] == DEFAULTS.get(k) for item in items for k in section.axes):
            conditions.append([
                nodes.Text("— は"),
                make_refnode(app.builder, docname, "index", "common-settings", nodes.Text("共通設定")),
                nodes.Text("と同じ"),
            ])
        if legend := KEY_LEGENDS.get(vid):
            conditions.append(legend)
        if conditions:
            parts.append(note_paragraph("共通の条件", conditions))
        expectations = list(expectation_notes(sid, items))
        if expectations:
            parts.append(note_paragraph("共通の期待値", expectations))
        detail = item_table(app, docname, table_id, sid, section, items)
        parts.append(nodes.container("", detail, classes=["needstable_wrapper"]))
    else:
        parts.append(nodes.paragraph("", "該当項目なし"))
    return parts


def build_matrices(app, doctree, docname):
    needtables = list(doctree.findall(Needtable))
    separate_items = {
        node["filter_func"]
        for node in needtables
        if "review-items" in node["classes"]
    }
    for node in needtables:
        is_matrix = "review-matrix" in node["classes"]
        is_items = "review-items" in node["classes"]
        if not (is_matrix or is_items):
            continue
        if node["filter_func"] not in SECTIONS:
            raise ExtensionError(f"{docname} の観点表に対応する計画がありません {node['filter_func']}")
        sid, vid, section = SECTIONS[node["filter_func"]]
        needs = SphinxNeedsData(app.env).get_needs_view()
        items = process_filters(app, needs, node.attributes, origin="needtable", location=node)
        items.sort(key=lambda item: item[node["sort"]])
        name = node["target_id"]
        if is_matrix:
            parts = build_matrix_parts(name + "-table_node", vid, section, items)
            if node["filter_func"] not in separate_items:
                parts.extend(build_items_parts(app, docname, name + "-cases", sid, vid, section, items))
            node.replace_self(parts)
        else:
            parts = build_items_parts(app, docname, name + "-cases", sid, vid, section, items)
            node.replace_self(parts)


def describe_section(table):
    """観点 need の本文をテスト内容に使い、元の need データは変えない。"""
    vid = table["ids"][0]
    content = next(table.findall(nodes.entry))
    paragraph = next(content.findall(nodes.paragraph))
    paragraph.insert(0, nodes.strong("", "テスト内容　"))
    content.insert(0, nodes.paragraph("", "", nodes.strong("", "テスト目的　"),
                                      nodes.Text(PURPOSES[vid])))


def describe_sections(app, doctree, docname):
    for table in doctree.findall(nodes.table):
        if "needs_type_test_view" in table["classes"]:
            describe_section(table)
