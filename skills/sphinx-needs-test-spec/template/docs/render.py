"""need と節を1行見出しの折り畳みにし、観点表・項目表・章番号・網羅性ページを加える。"""

import re

from docutils import nodes
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData
from sphinx_needs.nodes import Need

import audit
from tables import CONDITIONS, EXPECTATIONS, build, show

logger = logging.getLogger(__name__)

# need の種類ごとに、本文の下へ表示するフィールド。
FIELDS = {
    "design": {"design_test": "直接のテスト", "test_reason": "理由"},
    "waiver": audit.WAIVER_FIELDS,
}


class fold(nodes.General, nodes.Element):
    """見出しを番号と名前だけにした折り畳み。"""


def visit_fold(self, node):
    self.body.append(self.starttag(node, "details", CLASS="fold"))
    self.body.append(f'<summary>{self.encode(node["title"])}</summary><div class="fold-body">')


def depart_fold(self, node):
    self.body.append("</div></details>\n")


# 節の見出しを summary の中に置く。見出しと開閉の行を分けると、同じ名前が2行並ぶ。
def is_folded(self, node):
    return isinstance(node.parent, nodes.section) and self.section_level > 1


def visit_title(self, node):
    if is_folded(self, node):
        self.body.append('<details class="fold"><summary>')
    type(self).visit_title(self, node)


def depart_title(self, node):
    type(self).depart_title(self, node)
    if is_folded(self, node):
        self.body.append('</summary><div class="fold-body">\n')


def visit_section(self, node):
    type(self).visit_section(self, node)


def depart_section(self, node):
    if self.section_level > 1:
        self.body.append("</div></details>\n")
    type(self).depart_section(self, node)


def number_sections(app, env):
    """見出しと目次に、文書ごとの階層番号を付ける。"""
    def walk(toc, prefix, numbers):
        items = [child for child in toc if isinstance(child, nodes.list_item)]
        for count, item in enumerate(items, 1):
            reference = next(item.findall(nodes.reference))
            reference["secnumber"] = numbers[reference["anchorname"]] = (*prefix, count)
            for child in item.children[1:]:
                walk(child, (*prefix, count), numbers)

    for docname, toc in env.tocs.items():
        numbers = env.toc_secnumbers[docname] = {}
        # 先頭は文書名なので番号を付けず、その下の節から数える。
        for child in toc[0][1:]:
            walk(child, (), numbers)
    return []


def paragraph(*parts, style=None):
    return nodes.paragraph("", "", *(nodes.Text(p) if isinstance(p, str) else p for p in parts),
                           classes=[style] if style else [])


def labelled(label, *parts):
    return paragraph(nodes.strong("", label), "　", *parts)


def joined(parts, separator=" ／ "):
    return [node for part in parts for node in (nodes.Text(separator), part)][1:]


def table(rows):
    """行の値は文字列か node。先頭行を見出しにする。"""
    def line(cells):
        return nodes.row("", *(nodes.entry("", paragraph(cell) if cell else nodes.paragraph()) for cell in cells))

    columns = [nodes.colspec(colwidth=1) for _ in rows[0]]
    group = nodes.tgroup("", *columns, nodes.thead("", line(rows[0])), nodes.tbody("", *map(line, rows[1:])),
                         cols=len(columns))
    return nodes.table("", group)


def merge_matrix(made):
    """観点の空欄を上の行と結合し、項目も補足もない行に印を付ける。"""
    made["classes"].append("matrix")
    for row in next(made.findall(nodes.tbody)):
        if not any(cell.astext() for cell in row[2:]):
            row["classes"].append("uncovered")
        if row[0].astext():
            axis = row[0]
            row["classes"].append("axis")
        else:
            axis["morerows"] = axis.get("morerows", 0) + 1
            row.pop(0)


def merge_cases(made):
    """入力・条件、期待値、実行結果の区分と列名で2段の見出しにする。"""
    made["classes"].append("cases")
    head, body = next(made.findall(nodes.thead)), next(made.findall(nodes.tbody))
    names = body.pop(0)
    names.pop(0)
    head += names
    head[0][0]["morerows"] = 1
    styles = ["number"]
    for cell in head[0][1:]:
        if cell.astext():
            group = cell
            styles.append({"期待値": "expected", "実行結果": "result"}.get(cell.astext(), "input"))
            cell["classes"].append(styles[-1])
        else:
            group["morecols"] = group.get("morecols", 0) + 1
            head[0].remove(cell)
            styles.append(styles[-1])
    for row in body:
        for cell, style in zip(row, styles, strict=True):
            cell["classes"].append(style)


def check_titles(app, docname, source):
    """題名にバッククォートがあるブロックを知らせる。Markdown は警告せずに読み飛ばし、need が消える。"""
    for number, line in enumerate(source[0].splitlines(), 1):
        if re.match(r"`{3,}\{[^`]*`", line):
            logger.warning("題名のバッククォートを外す。このままでは need が読み込まれない", location=(docname, number))


def add_tables(app, doctree):
    """読み込み時に小節を足し、観点表と項目表も目次と章番号の対象にする。"""
    used = []
    needs = list(doctree.findall(Need))
    if needs:
        # 表と逆リンクはほかの文書の変更でも変わるため、差分ビルドでも毎回読み直す。
        app.env.note_reread()
    for need in needs:
        if "need-test_view" in need["classes"]:
            vid = need["ids"][0]
            if need.parent in used:
                logger.warning("1つの節に観点表は1つだけ置く。節を分ける %s", vid, location=need)
            used.append(need.parent)
            for title, role in (("観点表", "matrix"), ("項目表", "cases")):
                place = nodes.section("", nodes.title("", title), nodes.container(view=vid, role=role),
                                      ids=[f"{vid}-{role}"])
                doctree.note_explicit_target(place)
                need.parent += place
    # 報告書の表は Markdown で保存されている。画面では仕様書と同じ形にする。
    if app.env.docname.startswith("report_"):
        for made in doctree.findall(nodes.table):
            first = next(made.findall(nodes.entry)).astext()
            if first == "観点":
                merge_matrix(made)
            elif first == "No.":
                merge_cases(made)


class Coverage(SphinxDirective):
    """網羅性ページの判定・マトリックス・監査を、全文書を読み終えた後に差し込む。"""

    required_arguments = 1

    def run(self):
        self.env.note_reread()
        return [nodes.container(coverage=self.arguments[0])]


class Renderer:
    def __init__(self, app, docname):
        self.app, self.docname = app, docname
        self.needs = SphinxNeedsData(app.env).get_needs_view()

    def link(self, need):
        named = need["type"] == "test_view" or need["type"].endswith("_result")
        text = need["title"] if named else need["case_no"] or need["id"]
        return make_refnode(self.app.builder, self.docname, need["docname"], need["id"],
                            nodes.Text(text), need["title"])

    def links(self, needs):
        return nodes.inline("", "", *joined(map(self.link, needs), " "))

    def related(self, need):
        """前後の工程へのリンクを、両方向とも名前つきで返す。節の一覧は同じページにあるため除く。"""
        for option in self.app.config.needs_extra_links:
            name = option["option"]
            for key, label in ((name, option["outgoing"]), (f"{name}_back", option["incoming"])):
                found = [self.needs[nid] for nid in need[key] if nid in self.needs]
                if found and key != "in_spec_back":
                    yield labelled(label, self.links(found))

    def card(self, node, need):
        made = fold(ids=[need["id"]], title=f"{need['case_no'] or need['id']}　{need['title']}")
        made += node.children
        for key, label in FIELDS.get(need["type"], {}).items():
            made += labelled(label, need[key] or "未記入")
        for title, fields in (("入力・条件", CONDITIONS), ("期待値", EXPECTATIONS)):
            values = [f"{field['label']}　{show(field, need[key])}" for key, field in fields.items() if need[key]]
            if values:
                made += labelled(title, *joined(map(nodes.Text, values)))
        made += list(self.related(need))
        return made

    def view(self, node, need):
        """節の見出しの直下に、テスト目的とテスト内容を置く。"""
        made = [nodes.target("", "", ids=[need["id"]]), labelled("テスト目的", need["purpose"] or "未記入")]
        content = list(node.children)
        if content and isinstance(content[0], nodes.paragraph):
            content[0].insert(0, [nodes.strong("", "テスト内容"), nodes.Text("　")])
        return made + content

    def matrix(self, vid):
        section = build(self.needs, vid)
        rows = [list(row) for row in section.matrix]
        for index, item in enumerate(section.items, 2):
            rows[0][index] = nodes.reference("", item["case_no"], refid="case-" + item["id"], internal=True)
        made = table(rows)
        merge_matrix(made)
        policy = section.view["policy"]
        return [*([labelled("選定方針", policy)] if policy else []), made,
                labelled("選定理由", section.view["reason"] or "未記入")]

    def cases(self, vid):
        section = build(self.needs, vid)
        if not section.items:
            return [paragraph("項目なし")]
        rows = [list(row) for row in section.cases]
        omitted = any("—" in row for row in rows)
        for row, item in zip(rows[2:], section.items):
            row[0] = self.link(item)
        made = table(rows)
        for row, item in zip(next(made.findall(nodes.tbody))[1:], section.items):
            row["ids"] = ["case-" + item["id"]]
        merge_cases(made)
        conditions = [nodes.Text(text) for text in section.conditions]
        if omitted:
            conditions.insert(0, make_refnode(self.app.builder, self.docname, "index", "common-settings",
                                              nodes.Text("共通設定")))
        parts = []
        if conditions:
            parts.append(labelled("共通の条件", *joined(conditions)))
        if section.expectations:
            parts.append(labelled("共通の期待値", *joined(map(nodes.Text, section.expectations))))
        return [*parts, made]

    def coverage(self, part):
        report = audit.audit(self.needs)
        if part == "verdict":
            return [paragraph(nodes.strong("", report.verdict), style="verdict")]
        if part == "matrix":
            rows = [["要求", "仕様", "設計", "実装", "外部テスト", "結果"]]
            for requirement, spec, designs, implementations, items in audit.matrix(self.needs):
                results = [audit.outcome(self.needs, item) for item in items]
                failed = [f"{item['case_no']} {label}" for item, (label, _) in zip(items, results) if label != "合格"]
                rows.append([self.link(requirement), self.link(spec) if spec else "",
                             *(self.links(group) if group else "" for group in (designs, implementations)),
                             self.links(items) if items else "なし",
                             "、".join(failed) or ("合格" if items else "")])
            return [table(rows)]
        rows = [["確認", "満たす数", "指摘"]]
        for name, (total, problems) in report.checks.items():
            found = [part for nid, message in problems.items()
                     for part in (self.link(self.needs[nid]), f" {message}。 ")]
            rows.append([name, f"{total - len(problems)}/{total}",
                         nodes.inline("", "", *(nodes.Text(p) if isinstance(p, str) else p for p in found))
                         if found else "なし"])
        return [table(rows)]


def render(app, doctree, docname):
    renderer = Renderer(app, docname)
    for node in list(doctree.findall(Need)):
        need = renderer.needs[node["ids"][0]]
        if not need["hide"]:
            node.replace_self(renderer.view(node, need) if need["type"] == "test_view" else renderer.card(node, need))
    for place in list(doctree.findall(nodes.container)):
        if "view" in place:
            place.replace_self(getattr(renderer, place["role"])(place["view"]))
        elif "coverage" in place:
            place.replace_self(renderer.coverage(place["coverage"]))


def setup(app):
    app.add_node(fold, html=(visit_fold, depart_fold))
    app.add_node(nodes.title, override=True, html=(visit_title, depart_title))
    app.add_node(nodes.section, override=True, html=(visit_section, depart_section))
    app.add_directive("coverage", Coverage)
    app.connect("source-read", check_titles)
    app.connect("doctree-read", add_tables, priority=400)
    app.connect("env-get-updated", number_sections, priority=600)
    app.connect("doctree-resolved", render, priority=450)
