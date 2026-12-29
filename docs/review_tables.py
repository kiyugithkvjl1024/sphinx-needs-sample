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


VERDICT_LABELS = {
    "passed": "合格",
    "failed": "不合格",
    "error": "実行エラー",
    "skipped": "未実施",
}


def result_index(needs):
    """テスト項目 ID から実行結果 need と直接の対象外記録を引く索引を作る。"""
    results = {}
    waivers = {}
    for need in needs.values():
        if need["type"] in ("unit_result", "external_result"):
            for target in need.get("records") or ():
                results[target] = need
        elif need["type"] == "waiver" and need["approval"].startswith("承認済み") and need["reason"]:
            for target in need.get("waives") or ():
                waivers.setdefault(target, []).append(need)
    return results, waivers


def item_table(app, docname, table_id, sid, section, items, *,
               include_results=False, results=None, waivers=None):
    inputs = list(section.axes)
    outputs = item_columns(sid, items)
    extra_cols = 3 if include_results else 0
    classes = ["NEEDS_TABLE", "review-items"]
    if include_results:
        classes.append("report-items")
    table = nodes.table(classes=classes, ids=[table_id])
    group = nodes.tgroup(cols=1 + len(inputs) + len(outputs) + extra_cols)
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
    if include_results:
        first += nodes.entry("", nodes.paragraph("", "実行結果"), morecols=2)
        second += cell("結果", "report_verdict")
        second += cell("対象外の理由", "report_exclusion_reason")
        second += cell("テスト対象の版（Ver）", "report_tool_ver")
    group += nodes.thead("", first, second)
    body = nodes.tbody()
    group += body
    results = results or {}
    waivers = waivers or {}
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
        if include_results:
            record = results.get(item["id"])
            item_waivers = waivers.get(item["id"], [])
            verdict = record["verdict"] if record else "skipped"
            reason = " / ".join(w["reason"] for w in item_waivers) if verdict == "skipped" else ""
            verdict_text = "対象外" if reason else VERDICT_LABELS[verdict]
            if record:
                ref = make_refnode(app.builder, docname, record["docname"], record["id"],
                                   nodes.Text(verdict_text), record["title"])
                row += nodes.entry("", nodes.paragraph("", "", ref), classes=["report_verdict"])
            else:
                row += cell(verdict_text, "report_verdict")
            tool_ver = record["tool_ver"] if record else "—"
            row += cell(reason or "—", "report_exclusion_reason")
            row += cell(tool_ver, "report_tool_ver")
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


def build_items_parts(app, docname, table_id, sid, vid, section, items, *,
                      include_results=False, results=None, waivers=None):
    parts = [nodes.paragraph("", "", nodes.strong("", "項目表"))]
    if items:
        conditions = list(condition_notes(sid, items))
        if any(item[k] == DEFAULTS.get(k) for item in items for k in section.axes):
            target_doc = docname if include_results else "index"
            target_id = f"{docname.replace('_', '-')}-common-settings" if include_results else "common-settings"
            conditions.append([
                nodes.Text("— は"),
                make_refnode(app.builder, docname, target_doc, target_id, nodes.Text("共通設定")),
                nodes.Text("と同じ"),
            ])
        if legend := KEY_LEGENDS.get(vid):
            conditions.append(legend)
        if conditions:
            parts.append(note_paragraph("共通の条件", conditions))
        expectations = list(expectation_notes(sid, items))
        if expectations:
            parts.append(note_paragraph("共通の期待値", expectations))
        detail = item_table(
            app, docname, table_id, sid, section, items,
            include_results=include_results, results=results, waivers=waivers,
        )
        parts.append(nodes.container("", detail, classes=["needstable_wrapper"]))
    else:
        parts.append(nodes.paragraph("", "該当項目なし"))
    return parts


def build_matrices(app, doctree, docname):
    needtables = list(doctree.findall(Needtable))
    separate_items = {
        node["filter_func"]
        for node in needtables
        if "review-items" in node["classes"] or "report-items" in node["classes"]
    }
    needs = None
    results = waivers = None
    for node in needtables:
        is_matrix = "review-matrix" in node["classes"]
        is_report_items = "report-items" in node["classes"]
        is_items = "review-items" in node["classes"] or is_report_items
        if not (is_matrix or is_items):
            continue
        if node["filter_func"] not in SECTIONS:
            raise ExtensionError(f"{docname} の観点表に対応する計画がありません {node['filter_func']}")
        sid, vid, section = SECTIONS[node["filter_func"]]
        if needs is None:
            needs = SphinxNeedsData(app.env).get_needs_view()
        if is_report_items and results is None:
            results, waivers = result_index(needs)
        items = process_filters(app, needs, node.attributes, origin="needtable", location=node)
        items.sort(key=lambda item: item[node["sort"]])
        name = node["target_id"]
        if is_matrix:
            parts = build_matrix_parts(name + "-table_node", vid, section, items)
            if node["filter_func"] not in separate_items:
                parts.extend(build_items_parts(app, docname, name + "-cases", sid, vid, section, items))
            node.replace_self(parts)
        else:
            parts = build_items_parts(
                app, docname, name + "-cases", sid, vid, section, items,
                include_results=is_report_items, results=results, waivers=waivers,
            )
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
        elif {"needs_type_unit_spec", "needs_type_external_spec"}.intersection(table["classes"]):
            # focus レイアウトで非表示の対象要求を、概要の末尾から直接たどれるようにする。
            needs = SphinxNeedsData(app.env).get_needs_view()
            spec = needs[table["ids"][0]]
            paragraph = next(table.findall(nodes.paragraph))
            for target in spec["targets"]:
                if target in needs:
                    paragraph += nodes.Text(" ")
                    paragraph += make_refnode(app.builder, docname, needs[target]["docname"],
                                              target, nodes.Text(target), needs[target]["title"])


def _direct_ref(list_item):
    for child in list_item.children:
        if isinstance(child, nodes.bullet_list):
            continue
        for ref in child.findall(nodes.reference):
            return ref
    return None


def _assign_toc_numbers(bullet_list, prefix, secnumbers):
    count = 0
    for item in bullet_list.children:
        if not isinstance(item, nodes.list_item):
            continue
        ref = _direct_ref(item)
        if ref is None:
            continue
        count += 1
        number = (*prefix, count)
        anchor = ref.get("anchorname")
        if anchor is not None:
            secnumbers[anchor] = number
        ref["secnumber"] = number
        for child in item.children:
            if isinstance(child, nodes.bullet_list):
                _assign_toc_numbers(child, number, secnumbers)


def assign_section_numbers(app, env):
    """全文書で H2 以降の見出しに文書ごとの階層番号（1, 1.1, 1.1.1...）を振る。"""
    previous = getattr(env, "_doc_secnumbers", {})
    current = {}
    updated = []
    for docname, toc in env.tocs.items():
        secnumbers = {}
        for item in toc.children:
            if not isinstance(item, nodes.list_item):
                continue
            ref = _direct_ref(item)
            if ref is not None and "secnumber" in ref:
                del ref["secnumber"]
            for child in item.children:
                if isinstance(child, nodes.bullet_list):
                    _assign_toc_numbers(child, (), secnumbers)
        if secnumbers:
            env.toc_secnumbers[docname] = secnumbers
            current[docname] = secnumbers
        else:
            env.toc_secnumbers.pop(docname, None)
        if previous.get(docname, {}) != secnumbers:
            updated.append(docname)
    env._doc_secnumbers = current
    return updated


def _number_doctree_sections(section, prefix, secnumbers):
    count = 0
    for child in section.children:
        if not isinstance(child, nodes.section):
            continue
        count += 1
        number = (*prefix, count)
        anchor = "#" + child["ids"][0] if child.get("ids") else None
        if anchor is None or anchor not in secnumbers:
            title = next((c for c in child.children if isinstance(c, nodes.title)), None)
            if title is not None and not title.get("secnumber"):
                title["secnumber"] = number
        _number_doctree_sections(child, number, secnumbers)


def number_sections(app, doctree, docname):
    """doctree-resolved で動的追加された節にも同じ規則で階層番号を補う。"""
    secnumbers = app.env.toc_secnumbers.get(docname, {})
    for child in doctree.children:
        if isinstance(child, nodes.section):
            _number_doctree_sections(child, (), secnumbers)
