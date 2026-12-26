"""節の設計理由を示し、同じテスト項目から星取り表と2段見出しの項目表を作る。"""

from docutils import nodes
from sphinx.errors import ExtensionError
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData
from sphinx_needs.directives.needtable import Needtable
from sphinx_needs.filter_common import process_filters

from case_defaults import DEFAULTS, extra_delta
from matrix import AXES, PLAN
from rationale import DECISIONS, PURPOSES, Decision, omission_review, row_note


SECTIONS = {
    f"matrix.select({sid},{vid})": (vid, section)
    for features in PLAN.values() for sid, feature in features.items()
    for vid, section in feature.sections.items()
}


def design_notes(vid, section):
    decision = DECISIONS.get(vid, Decision())
    box = nodes.container(classes=["test-rationale"])
    if decision.why.strip():
        box += nodes.paragraph("", "", nodes.strong("", "選定理由"), nodes.Text("　" + decision.why))
    _, _, issues = omission_review(section, decision)
    for message in issues:
        box += nodes.paragraph("", "要確認　" + message, classes=["decision-error"])
    return box


def cell(text, role):
    return nodes.entry("", nodes.paragraph("", text), classes=[role])


def star_table(table_id, vid, section, items):
    table = nodes.table(classes=["NEEDS_TABLE", "review-matrix"], ids=[table_id])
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
    for index, key in enumerate(section.axes):
        values = dict.fromkeys(combo[index] for combo in section.required)
        for pos, value in enumerate(values):
            row = nodes.row()
            if pos == 0:
                axis = cell(AXES[key][0], "axis")
                if len(values) > 1:
                    axis["morerows"] = len(values) - 1
                row += axis
                row["classes"].append("axis-start")
            row += cell(value, "choice")
            selected = [item[key] == value for item in items]
            if not any(selected):
                row["classes"].append("uncovered")
            for match in selected:
                row += cell("○" if match else "", "selected" if match else "blank")
            row += cell(row_note(vid, key, value), "row-note")
            body += row
    return table


def build_matrices(app, doctree, docname):
    for node in list(doctree.findall(Needtable)):
        if "review-matrix" not in node["classes"]:
            continue
        if node["filter_func"] not in SECTIONS:
            raise ExtensionError(f"{docname} の観点表に対応する計画がありません {node['filter_func']}")
        vid, section = SECTIONS[node["filter_func"]]
        needs = SphinxNeedsData(app.env).get_needs_view()
        items = process_filters(app, needs, node.attributes, origin="needtable", location=node)
        items.sort(key=lambda item: item[node["sort"]])
        # 凡例と星取り表の間には挟まず、節の説明に続けて表示する。
        notes = design_notes(vid, section)
        if notes.children:
            parent = node.parent
            index = parent.index(node)
            while index and isinstance(parent[index - 1], nodes.target):
                index -= 1
            if index and isinstance(parent[index - 1], nodes.paragraph):
                index -= 1
            parent.insert(index, notes)
        table = star_table(node["target_id"] + "-table_node", vid, section, items)
        node.replace_self(nodes.container("", table, classes=["needstable_wrapper"]))


def describe_section(table):
    """観点 need の本文をテスト内容に使い、元の need データは変えない。"""
    vid = table["ids"][0]
    content = next(table.findall(nodes.entry))
    paragraph = next(content.findall(nodes.paragraph))
    paragraph.insert(0, nodes.strong("", "テスト内容　"))
    content.insert(0, nodes.paragraph("", "", nodes.strong("", "テスト目的　"),
                                      nodes.Text(PURPOSES[vid])))


def group_columns(app, doctree, docname):
    for table in doctree.findall(nodes.table):
        if "needs_type_test_view" in table["classes"]:
            describe_section(table)
    tables = [t for t in doctree.findall(nodes.table) if "review-items" in t["classes"]]
    if not tables:
        return
    items = {
        n["case_no"]: n for n in SphinxNeedsData(app.env).get_needs_view().values()
        if n["type"] == "test"
    }
    for table in tables:
        # docutils の morecols / morerows は現在のセルを除いた追加の列・行数。
        head = next(table.findall(nodes.thead))
        body = next(table.findall(nodes.tbody))
        # 見出しの文言や列数に依存せず、最初の exp_* 列で区切る。
        split = next(i for i, cell in enumerate(body[0])
                     if any(c.startswith("needs_exp_") for c in cell["classes"]))
        first, *columns = head[0].children
        columns[split - 2][0] = nodes.paragraph("", "その他の差分")
        first["morerows"] = 1
        inputs = nodes.entry("", nodes.paragraph("", "入力・条件"), morecols=split - 2)
        outputs = nodes.entry("", nodes.paragraph("", "期待値"), morecols=len(columns) - split)
        head[0] = nodes.row("", first, inputs, outputs)
        head += nodes.row("", *columns)
        heading = table.parent.previous_sibling()
        while isinstance(heading, nodes.target):
            heading = heading.previous_sibling()
        if not isinstance(heading, nodes.paragraph):
            raise ExtensionError(f"{docname} の項目表の直前に見出しの段落が必要です")
        heading += nodes.Text("　— は")
        heading += make_refnode(app.builder, docname, "index", "common-settings", nodes.Text("共通設定"))
        heading += nodes.Text("と同じ")

        # 項目No.から、同じ need の詳細な手順と判定基準を開けるようにする。
        for row in body.children:
            cell = row[0][0]
            number = cell.astext()
            if number in items:
                item = items[number]
                row["ids"].append("case-" + item["id"])
                cell[0] = make_refnode(app.builder, docname, item["docname"], item["id"],
                                       nodes.Text(number), item["title"])
                for entry in row.children[1:split]:
                    field = next(c.removeprefix("needs_") for c in entry["classes"]
                                 if c.startswith("needs_"))
                    if field == "input_note":
                        entry[0] = nodes.paragraph("", extra_delta(item))
                    elif field in DEFAULTS and entry.astext() == DEFAULTS[field]:
                        entry[0] = nodes.paragraph("", "—")
