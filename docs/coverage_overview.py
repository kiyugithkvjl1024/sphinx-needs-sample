"""監査結果から網羅性、仕様別の追跡表、指摘を生成する。"""

from collections import Counter, defaultdict

from docutils import nodes
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData

from audit_cases import audit_report, coverage_counts


COVERAGE = {
    "spec_gap": ("仕様", "外部テスト"),
    "req_gap": ("要求", "外部テスト"),
    "design_gap": ("テストが必要な設計", "単体・外部テスト"),
}
CHECKS = {
    "chain": "本流", "links": "親リンク・種別", "target": "検証対象", "decision": "設計の要否",
    "untested": "テスト仕様なし", "levels": "適用表", "views": "必須観点",
    "empty": "項目なし", "orphan": "観点への所属", "items": "組み合わせ",
    "omissions": "省略理由", "values": "観点値", "condition": "入力条件",
    "expectations": "期待値", "number": "項目番号", "failed": "実行結果",
    "unknown": "実行結果", "pending": "テスト仕様の実行状況",
}
VERDICTS = {
    "passed": "合格", "failed": "不合格", "error": "実行エラー",
    "skipped": "未実施", "unknown": "判定不能",
}


def jump(label, anchor):
    return nodes.reference("", label, refuri="#" + anchor, internal=True)


def line(style, *parts):
    return nodes.paragraph("", "", *(nodes.Text(p) if isinstance(p, str) else p for p in parts),
                           classes=[style] if style else [])


def entry(*paragraphs):
    return nodes.entry("", *paragraphs)


def table(style, headings, widths, body):
    group = nodes.tgroup(cols=len(headings))
    for width in widths:
        group += nodes.colspec(colwidth=width)
    group += nodes.thead("", nodes.row("", *(entry(line(None, h)) for h in headings)))
    group += nodes.tbody("", *body)
    return nodes.table("", group, classes=[style])


def result_link(item, accepted, link):
    result = accepted.get(item["id"])
    if result is None:
        return nodes.inline("", "判定不能", classes=["trace-issue"])
    verdict = result["verdict"]
    evidence = link(result, VERDICTS.get(verdict, verdict))
    if verdict != "passed":
        evidence["classes"].append("trace-issue")
    return evidence


def external_items(rows, findings):
    """監査と同じく、同じ外部テスト仕様内の観点に所属する直接リンクだけを表示する。"""
    verified = defaultdict(list)
    for item in sorted(rows.values(), key=lambda node: (node.get("case_no", ""), node["id"])):
        if item["type"] != "test" or any(item["id"] in findings[k] for k in ("links", "target")):
            continue
        if len(item["checks"]) != 1 or len(item["covers"]) != 1:
            continue
        sid, = item["checks"]
        view = rows.get(item["covers"][0])
        if (rows[sid]["type"] != "external_spec" or not view or view["type"] != "test_view"
                or view["in_spec"] != [sid]):
            continue
        for target in item["verifies"]:
            verified[target].append(item)
    return verified


def trace_matrix(rows, findings, accepted, link):
    body = []
    verified = external_items(rows, findings)
    for spec in (n for n in rows.values() if n["type"] == "spec"):
        spid = spec["id"]
        chain = entry()
        for did in spec["designs_back"]:
            if did not in findings["links"]:
                design = rows[did]
                chain += line(None, link(design, did))
                impl = [link(rows[iid], iid) for iid in design["implements_back"]
                        if iid not in findings["links"]]
                for implementation in impl:
                    chain += line(None, "→ ", implementation)
                if did in findings["chain"]:
                    chain += line("trace-issue", "実装に差分あり")
                if did in findings["design_gap"]:
                    chain += line("trace-issue", "設計の直接検証なし")
        if not chain.children:
            chain += line("trace-issue", "対応設計なし")

        requirement = entry()
        if spid in findings["links"]:
            requirement += line("trace-issue", "要求リンク不備")
        else:
            rid, = spec["specifies"]
            req = rows[rid]
            requirement += line(None, link(req, rid))
            if rid in findings["req_gap"]:
                requirement += line("trace-issue", "要求の直接検証なし")
            for sid in req["targets_back"]:
                if rows[sid]["type"] == "unit_spec" and sid not in findings["links"]:
                    requirement += line("trace-shortcut", link(rows[sid], "単体 " + sid))

        evidence = entry()
        for item in verified[spid]:
            evidence += line(None, link(item, item["case_no"] or item["id"]),
                             " → ", result_link(item, accepted, link))
        if not evidence.children:
            evidence += line("trace-issue", "直接リンクなし")
        body.append(nodes.row("", requirement,
                              entry(line(None, link(spec, spid)), line(None, spec["title"])),
                              chain, evidence, ids=["trace-" + spid]))
    return table("trace-matrix", ["要求", "仕様", "設計 → 実装", "外部項目 → 判定"],
                 [19, 36, 22, 23], body)


def audit_findings(rows, findings, accepted, link):
    body = []
    labels = {key: label for key, (label, _) in COVERAGE.items()} | CHECKS
    for category, label in labels.items():
        for nid, detail in sorted(findings[category].items()):
            need = rows[nid]
            number = need.get("case_no")
            evidence = [link(need, f"{number} ({nid})" if number else nid)]
            if nid in accepted and category in ("failed", "unknown"):
                result = accepted[nid]
                evidence += [" → ", result_link(need, accepted, link)]
                detail = result["content"].partition(f"**{result['verdict']}**")[2].strip() or (
                    VERDICTS.get(result["verdict"], result["verdict"])
                )
            body.append(nodes.row("", entry(line(None, label)), entry(line(None, *evidence)),
                                  entry(line(None, detail))))
    if not body:
        return None
    return table("audit-findings", ["観点", "対象", "指摘"], [20, 30, 50], body)


def overview(app, doctree, docname):
    if docname != "coverage":
        return
    placeholders = {name: next(n for n in doctree.findall(nodes.container) if name in n["classes"])
                    for name in ("coverage-overview", "trace-placeholder", "audit-placeholder")}
    box = placeholders["coverage-overview"]
    needs = SphinxNeedsData(app.env).get_needs_view()
    rows, findings, accepted = audit_report(needs.values())

    def link(need, label):
        return make_refnode(app.builder, docname, need["docname"], need["id"],
                            nodes.Text(label), need["title"])

    cases = [node for node in rows.values() if node["type"] == "test"]
    counts = Counter(accepted[item["id"]]["verdict"] if item["id"] in accepted else "unknown"
                     for item in cases)
    incomplete = any(findings.values())
    banner = nodes.container(classes=["coverage-verdict", "incomplete" if incomplete else "complete"])
    banner += line("verdict-title", nodes.strong("", "未完" if incomplete else "完了"),
                   f"{len(cases)}項目中{counts['passed']}件合格")
    causes = [f"{label} {counts[key]}件" for key, label in VERDICTS.items()
              if key != "passed" and counts[key]]
    if incomplete:
        counts_text = " ／ ".join(causes) + "　" if causes else ""
        banner += line("verdict-detail", counts_text, jump("監査の指摘", "sec-audit"))
    box += banner

    box += line("overview-label", "直接網羅（項目あり／対象）")
    for group, _, covered, total in coverage_counts(rows, findings):
        title, method = COVERAGE[group]
        count = f"{covered}/{total}" if total else "対象なし"
        box += line("coverage-metric", nodes.strong("", title), nodes.inline("", count),
                    nodes.inline("", method))
    box += line("overview-checks", jump("トレーサビリティマトリックス", "sec-trace"))

    placeholders["trace-placeholder"].replace_self(trace_matrix(rows, findings, accepted, link))
    details = audit_findings(rows, findings, accepted, link)
    anchor = placeholders["audit-placeholder"]
    if details is None:
        anchor.parent.remove(anchor)
    else:
        anchor.replace_self(details)
