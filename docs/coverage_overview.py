"""監査で採用した項目と結果から、レビューの入口と根拠へのリンクを作る。"""

from collections import Counter

from docutils import nodes
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData

from audit_cases import audit_report, coverage_counts


# 網羅の判定と実行の判定は独立。異常時は該当する抽出表へ直接案内する。
COVERAGE = {
    "spec_gap": ("仕様", "外部テスト", "sec-spec-list", "sec-spec-gap"),
    "req_gap": ("要求", "外部テスト", "sec-req-list", "sec-req-gap"),
    "design_gap": ("テストが必要な設計", "単体・外部テスト", "sec-design-list", "sec-design-gap"),
}
CHECKS = {
    "chain": "本流の接続", "links": "親・種別", "target": "検証対象", "decision": "設計の要否",
    "untested": "テスト仕様なし", "levels": "適用表", "views": "必須観点",
    "empty": "項目なし", "orphan": "観点への所属", "items": "組み合わせ",
    "omissions": "省略理由", "values": "観点値", "condition": "入力条件",
    "expectations": "期待値", "number": "項目番号",
}
VERDICTS = {
    "failed": "不合格", "error": "実行エラー", "skipped": "未実施", "unknown": "判定不能",
}


def jump(label, anchor):
    return nodes.reference("", label, refuri="#" + anchor, internal=True)


def line(style, *parts):
    return nodes.paragraph("", "", *(nodes.Text(p) if isinstance(p, str) else p for p in parts),
                           classes=[style])


def overview(app, doctree, docname):
    if docname != "coverage":
        return
    box = next(n for n in doctree.findall(nodes.container) if "coverage-overview" in n["classes"])
    needs = SphinxNeedsData(app.env).get_needs_view()
    rows, findings, accepted = audit_report(needs.values())

    def link(need, label):
        return make_refnode(app.builder, docname, need["docname"], need["id"],
                            nodes.Text(label), need["title"])

    cases = sorted((n for n in rows.values() if n["type"] == "test"), key=lambda n: n["case_no"])
    counts = Counter(accepted[item["id"]]["verdict"] if item["id"] in accepted else "unknown"
                     for item in cases)
    gaps = [key for key in COVERAGE if findings[key]]
    problems = [key for key in CHECKS if findings[key]]
    incomplete = any(findings.values())
    banner = nodes.container(classes=["coverage-verdict", "incomplete" if incomplete else "complete"])
    banner += line("verdict-title", nodes.strong("", "未完" if incomplete else "完了"),
                   f"{len(cases)}項目中{counts['passed']}件合格")
    causes = [f"{label} {counts[key]}件" for key, label in VERDICTS.items() if counts[key]]
    if gaps:
        causes.append("直接リンクに不足あり")
    if problems:
        causes.append("計画・記述・リンクに不備あり")
    if not causes and incomplete:
        causes.append("テスト仕様に未完あり")
    banner += line("verdict-detail", " ／ ".join(causes) if causes else "全項目が合格し、監査にも不備はありません。")
    box += banner

    box += line("overview-label", "項目の網羅状況（直接リンクあり／対象）")
    for group, _, covered, total in coverage_counts(rows, findings):
        title, method, detail, missing = COVERAGE[group]
        count = f"{covered}/{total}" if total else "対象なし"
        gap = total - covered
        box += line("coverage-metric", nodes.strong("", title), nodes.inline("", count),
                    nodes.inline("", method), jump(f"不足 {gap}件" if gap else "内訳", missing if gap else detail))

    checks = line("overview-checks", nodes.strong("", "本流・計画・項目記述"))
    if problems:
        for key in problems:
            checks += jump(f"{CHECKS[key]} {len(findings[key])}件", "sec-audit-" + key)
    else:
        checks += jump("不備なし", "sec-audit")
    box += checks

    if incomplete:
        box += line("overview-label", "未完の理由と確認先")
        for group in gaps:
            for nid in sorted(findings[group]):
                box += line("review-issue", jump(findings[group][nid], COVERAGE[group][-1]),
                            "　", link(rows[nid], rows[nid]["title"]))
        for item in cases:
            cid = item["id"]
            result = accepted.get(cid)
            verdict = result["verdict"] if result else "unknown"
            if verdict == "passed":
                continue
            issue = nodes.container(classes=["review-issue"])
            issue += line("issue-title", link(item, item["case_no"] or cid), "　", item["title"])
            if result:
                # 補足は実行記録の末尾。判定や件数の算出には本文を使わない。
                reason = result["content"].partition(f"**{verdict}**")[2].strip()
                issue += line("issue-evidence", link(result, VERDICTS[verdict] + "の記録"), reason)
            else:
                reason = findings["unknown"].get(cid, "項目の所属を確認してください")
                issue += line("issue-evidence", jump("判定不能", "sec-unknown" if cid in findings["unknown"]
                                                      else "sec-audit"), "　", reason)
            box += issue
        if problems:
            box += line("issue-evidence", jump("監査の詳細", "sec-audit"))
        if findings["pending"]:
            box += line("issue-evidence", jump("未完のテスト仕様", "sec-pending"))

    # この例を成り立たせるリンクが外れたときは、古い経路を案内しない。
    item = rows.get("TC_RECOVER")
    if (item and {"REQ_CSV_IMP", "SP_RECOVER"} <= set(item["verifies"])
            and "TC_RECOVER" in accepted and "TC_RECOVER" not in findings["target"]
            and "TC_RECOVER" not in findings["orphan"] and "SP_RECOVER" not in findings["spec_gap"]):
        result = accepted["TC_RECOVER"]
        box += line("trace-example", nodes.strong("", "追跡例　異常終了後の再実行"),
                    link(rows["REQ_CSV_IMP"], "要求"), " → ", link(rows["SP_RECOVER"], "再実行の仕様"),
                    " → ", link(item, item["case_no"] + " の条件・期待値"), " → ", link(result, "実行結果"))
