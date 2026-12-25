"""同じテスト項目から静的な星取り表と2段見出しの項目表を作る。"""

from docutils import nodes
from sphinx.errors import ExtensionError
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData
from sphinx_needs.directives.needtable import Needtable
from sphinx_needs.filter_common import process_filters

from matrix import AXES, PLAN


SECTIONS = {
    f"matrix.select({sid},{vid})": section
    for features in PLAN.values() for sid, feature in features.items()
    for vid, section in feature.sections.items()
}


def cell(text, role):
    return nodes.entry("", nodes.paragraph("", text), classes=[role])


def star_table(table_id, section, items):
    table = nodes.table(classes=["NEEDS_TABLE", "review-matrix"], ids=[table_id])
    group = nodes.tgroup(cols=2 + len(items))
    table += group
    for index in range(2 + len(items)):
        group += nodes.colspec(colwidth=1, stub=index == 0)

    headings = nodes.row("", cell("観点", "axis"), cell("値", "choice"))
    for item in items:
        link = nodes.reference("", item["case_no"], refid="case-" + item["id"], internal=True)
        headings += nodes.entry("", nodes.paragraph("", "", link), classes=["case-link"])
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
            body += row
    return table


def build_matrices(app, doctree, docname):
    for node in list(doctree.findall(Needtable)):
        if "review-matrix" not in node["classes"]:
            continue
        section = SECTIONS.get(node["filter_func"])
        if section is None:
            raise ExtensionError(f"{docname} の観点表に対応する計画がありません {node['filter_func']}")
        needs = SphinxNeedsData(app.env).get_needs_view()
        items = process_filters(app, needs, node.attributes, origin="needtable", location=node)
        items.sort(key=lambda item: item[node["sort"]])
        table = star_table(node["target_id"] + "-table_node", section, items)
        node.replace_self(nodes.container("", table, classes=["needstable_wrapper"]))


def group_columns(app, doctree, docname):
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
        first["morerows"] = 1
        inputs = nodes.entry("", nodes.paragraph("", "入力・条件"), morecols=split - 2)
        outputs = nodes.entry("", nodes.paragraph("", "期待値"), morecols=len(columns) - split)
        head[0] = nodes.row("", first, inputs, outputs)
        head += nodes.row("", *columns)

        # 項目No.から、同じ need の詳細な手順と判定基準を開けるようにする。
        for row in body.children:
            cell = row[0][0]
            number = cell.astext()
            if number in items:
                item = items[number]
                row["ids"].append("case-" + item["id"])
                cell[0] = make_refnode(app.builder, docname, item["docname"], item["id"],
                                       nodes.Text(number), item["title"])
