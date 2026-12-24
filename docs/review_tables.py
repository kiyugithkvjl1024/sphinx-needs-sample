"""Sphinx-Needs が生成した項目表の入力列を、静的な2段見出しにまとめる。"""

from docutils import nodes
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData


def group_inputs(app, doctree, docname):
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
        first, *inputs, last = head[0].children
        first["morerows"] = last["morerows"] = 1
        group = nodes.entry("", nodes.paragraph("", "入力・条件"), morecols=len(inputs) - 1)
        head[0] = nodes.row("", first, group, last)
        head += nodes.row("", *inputs)

        # 項目No.から、同じ need の詳細な手順と判定基準を開けるようにする。
        for row in next(table.findall(nodes.tbody)).children:
            cell = row[0][0]
            number = cell.astext()
            if number in items:
                item = items[number]
                cell[0] = make_refnode(app.builder, docname, item["docname"], item["id"],
                                       nodes.Text(number), item["title"])
