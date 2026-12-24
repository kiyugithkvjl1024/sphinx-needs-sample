"""Sphinx-Needs が生成した項目表の入力列と期待値列を、静的な2段見出しにまとめる。"""

from docutils import nodes
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData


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
                cell[0] = make_refnode(app.builder, docname, item["docname"], item["id"],
                                       nodes.Text(number), item["title"])
