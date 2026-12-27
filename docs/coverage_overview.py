"""監査結果から、判定・処置が必要なもの・件数・全件表・変更の影響の各ページを作る。"""

from collections import defaultdict
from html import escape
import json

from docutils import nodes
from sphinx.util.nodes import make_refnode
from sphinx_needs.data import SphinxNeedsData

import changes
import health
from audit_cases import SCOPE, WAIVER_FIELDS, audit_report
from matrix import expected_observations


# 分類ごとに、不足している段と次の処置を定める。
ACTIONS = {
    "chain": ("次の工程", "次の工程を追加するか、リンクを直す"),
    "links": ("親リンク・種別", "親の ID と種別を直す"),
    "target": ("検証対象", "verifies を同じ要求の仕様・設計・実装に直す"),
    "spec_gap": ("外部テスト", "外部テスト項目を追加し、verifies に指定する"),
    "req_gap": ("外部テスト", "要求全体を代表する外部テスト項目を指定する"),
    "design_gap": ("単体・外部テスト", "設計を直接検証する項目を追加する"),
    "decision": ("設計の要否", "design_test と test_reason を記入する"),
    "untested": ("テスト仕様", "テスト仕様を追加する"),
    "levels": ("適用表", "PLAN とテスト仕様をそろえる"),
    "views": ("観点グループ", "PLAN と節をそろえる"),
    "empty": ("テスト項目", "節に項目を追加する"),
    "orphan": ("観点への所属", "covers を同じテスト仕様の節に直す"),
    "items": ("組み合わせ", "項目を追加するか、理由を付けて省略する"),
    "omissions": ("省略理由", "省略理由を記入する"),
    "waiver": ("省略の記録", "省略の記録を5項目そろえる"),
    "values": ("観点値", "観点値を選択肢に合わせる"),
    "condition": ("入力条件", "入力条件を観点値に合わせる"),
    "expectations": ("期待値", "観測点ごとの期待値を記入する"),
    "number": ("項目番号", "項目番号の重複・書式を直す"),
    "failed": ("実行結果", "原因を直して再実行する"),
    "unknown": ("実行結果", "対象の版と環境で実行する"),
    "stale": ("合格の鮮度", "変更後の内容で再実行する"),
}
GROUPS = {
    "gap": "仕様・テスト仕様　リンク・項目の抜け",
    "run": "テスト結果　失敗・未実施",
    "stale": "テスト結果　合格後の変更（要再確認）",
}
VERDICTS = {
    "passed": "合格", "failed": "不合格", "error": "実行エラー",
    "skipped": "未実施",
}
KINDS = {
    "req": "要求", "spec": "仕様", "design": "設計", "impl": "実装", "test": "テスト項目",
    "unit_result": "テスト結果", "external_result": "テスト結果",
}


def line(style, *parts):
    return nodes.paragraph("", "", *(nodes.Text(p) if isinstance(p, str) else p for p in parts),
                           classes=[style] if style else [])


def entry(*paragraphs, style=None):
    return nodes.entry("", *(p if isinstance(p, nodes.Node) else line(None, p) for p in paragraphs),
                       classes=[style] if style else [])


def table(style, headings, widths, body):
    group = nodes.tgroup(cols=len(headings))
    for width in widths:
        group += nodes.colspec(colwidth=width)
    group += nodes.thead("", nodes.row("", *(entry(h) for h in headings)))
    group += nodes.tbody("", *body)
    return nodes.table("", group, classes=["coverage-table", "colwidths-given", style])


def raw(text):
    return nodes.raw("", text, format="html")


def state_bar(title, population, states, counts):
    total = sum(counts.values())
    bar = "".join(f'<span class="state-{key}" style="flex-grow:{counts[key]}"></span>'
                  for key in states if counts[key])
    legend = "".join(
        f'<li class="{"" if counts[key] else "zero"}"><i class="state-{key}"></i>'
        f'{escape(label)} <b>{counts[key]}/{total}</b></li>' for key, label in states.items())
    return [
        line("overview-label", nodes.strong("", title), "　" + population),
        raw(f'<div class="state-bar" aria-hidden="true">{bar}</div><ul class="state-legend">{legend}</ul>'),
    ]


class Report:
    """1回の監査結果と、ページ間リンクの作り方をまとめる。"""

    def __init__(self, app, docname):
        self.app, self.docname = app, docname
        needs = SphinxNeedsData(app.env).get_needs_view()
        self.rows, self.findings, self.accepted = audit_report(needs.values())
        self.priority = health.priorities(self.rows)
        self.ledger = changes.load()
        self.now = changes.current()
        self.problems = health.problems(self.findings)

    def link(self, need, label=None):
        return make_refnode(self.app.builder, self.docname, need["docname"], need["id"],
                            nodes.Text(label or need["id"]), need["title"])

    def page(self, docname, label, suffix=""):
        uri = self.app.builder.get_relative_uri(self.docname, docname) + suffix
        return nodes.reference("", label, refuri=uri, internal=True)

    def url(self, need):
        return self.app.builder.get_relative_uri(self.docname, need["docname"]) + "#" + need["id"]

    def explore(self, nid, label="影響範囲"):
        return self.page("explore", label, "#" + nid)

    def level(self, nid):
        return health.PRIORITIES.get(self.priority.get(nid), "—")

    def rank(self, nid):
        order = list(health.PRIORITIES)
        return order.index(self.priority[nid]) if nid in self.priority else len(order)

    def number(self, need):
        return need.get("case_no") or need["id"]

    def tested(self):
        return changes.moment(SCOPE["run"])

    def changed(self, nid):
        """最終実行後に変わった項目は、記録済みの日付が古いことを明示する。"""
        if self.now.get(nid) != self.ledger["tested"]["needs"].get(nid):
            return "最終実行より後"
        return changes.moment(self.ledger["changed"].get(nid))

    # 判定カード

    def verdict(self):
        status = health.verdict(self.rows, self.findings)
        waiting = len(health.pending_waivers(self.rows))
        style = {"不可": "incomplete", "条件付き可": "conditional", "可": "complete"}[status]
        box = nodes.container(classes=["coverage-verdict", style])
        box += line("verdict-title", nodes.strong("", status))
        box += line("verdict-detail", {
            "不可": "テスト仕様の網羅またはテスト結果に不足がある。下の指摘を処置する。",
            "条件付き可": f"テスト仕様の必須の網羅とテスト結果に不足はない。残る条件は、省略・対象外{waiting}件の承認である。",
            "可": "テスト仕様の必須の網羅とテスト結果に不足はなく、省略・対象外はすべて承認済みである。",
        }[status])

        figures = nodes.bullet_list(classes=["verdict-figures"])
        for count, label, anchor in (
            (len(self.problems["gap"]), "仕様・テスト仕様の抜け", "sec-action"),
            (len(self.problems["run"]) + len(self.problems["stale"]), "テスト結果の失敗・未実施・要再確認", "sec-action"),
            (waiting, "省略・対象外の承認待ち", "sec-waivers"),
        ):
            jump = nodes.reference("", "", nodes.strong("", f"{count}件"), nodes.Text(label),
                                   refuri="#" + anchor, internal=True)
            figures += nodes.list_item("", line(None, jump), classes=["alert" if count else "clear"])
        return [box, figures, *self.state_bars(), self.delta()]

    def state_bars(self):
        """テスト仕様の網羅とテスト結果を、母集団の異なる2本の棒に分ける。"""
        spec = health.specification_counts(self.rows)
        result = health.result_counts(self.rows, self.findings, self.accepted)
        return [
            *state_bar("テスト仕様の網羅", f"組み合わせ候補{sum(spec.values())}通りに対する項目の有無",
                       health.SPEC_STATES, spec),
            *state_bar("テスト結果", f"定義済みの{sum(result.values())}項目を実行した結果",
                       health.RESULT_STATES, result),
        ]

    def delta(self):
        base = self.ledger["baseline"]
        now, before = set(changes.gap_keys(self.findings)), set(base["gaps"])
        changed = len(changes.compare(base["needs"], self.now))
        return line("overview-delta",
                    f"前回の公開版（{base['commit']}）から、抜け・失敗の新規 +{len(now - before)}件、"
                    f"解消 −{len(before - now)}件、内容の変更 {changed}件（",
                    self.page("changes", "変更の影響"), f"）。最終実行 {self.tested()}。")

    # 処置が必要なもの

    def actions(self):
        parts = []
        for group, title in GROUPS.items():
            found = sorted(self.problems[group], key=lambda f: (
                self.rank(f[1]), list(ACTIONS).index(f[0]), self.number(self.rows[f[1]])))
            if not found:
                continue
            make = {"gap": self.gap_row, "run": self.run_row}.get(group)
            body = [make(*finding) for finding in found] if make else list(self.stale_rows(found))
            subject = "対象" if group == "gap" else "テスト結果"
            parts += [line("finding-title", nodes.strong("", f"{title}　{len(found)}件")),
                      table("audit-findings", [subject, "優先度", "不足している段", "指摘", "次の処置"],
                            [28, 10, 16, 24, 22], body)]
        return parts or [line(None, "仕様・テスト仕様の抜けはない。テスト結果に失敗・未実施・要再確認はない。")]

    def gap_row(self, category, nid, detail):
        need = self.rows[nid]
        stage, action = ACTIONS[category]
        return nodes.row("", entry(line(None, self.link(need, self.number(need))), need["title"]),
                         entry(self.level(nid)), entry(stage), entry(detail), entry(action))

    def run_row(self, category, nid, detail):
        item, result = self.rows[nid], self.accepted.get(nid)
        stage, action = ACTIONS[category]
        shown = [detail]
        if result:
            reason = result["content"].partition(f"**{result['verdict']}**")[2].strip()
            shown = [VERDICTS[result["verdict"]], *([reason] if reason else [])]
        return nodes.row(
            "", entry(line(None, self.link(result) if result else "結果なし"),
                      line("trace-shortcut", "対象項目　", self.link(item, self.number(item)), "　" + item["title"])),
            entry(self.level(nid)), entry(stage), entry(*shown), entry(action))

    def stale_rows(self, found):
        """同じ変更で古くなった結果は、処置も同じなので1行にまとめる。"""
        causes = defaultdict(list)
        for _, nid, detail in found:
            causes[detail].append(nid)
        stage, action = ACTIONS["stale"]
        for detail, ids in causes.items():
            yield nodes.row(
                "", entry(self.results(ids), line("trace-shortcut", "対象項目　", *self.numbers(
                    self.rows[nid] for nid in ids).children)),
                entry(self.level(ids[0])), entry(stage), entry(detail), entry(action))

    def results(self, ids):
        links = nodes.paragraph()
        for nid in ids:
            links += [self.link(self.accepted[nid]), nodes.Text(" ")]
        return links

    def numbers(self, items):
        links = nodes.paragraph()
        for item in sorted(items, key=self.number):
            links += [self.link(item, self.number(item)), nodes.Text(" ")]
        return links

    def waivers(self):
        body = []
        records = [n for n in self.rows.values() if n["type"] == "waiver"]
        for need in sorted(records, key=lambda n: (n["approval"] != health.UNAPPROVED, n["docname"])):
            targets = [part for nid in need["waives"] if nid in self.rows
                       for part in ("　", self.link(self.rows[nid]))]
            body.append(nodes.row(
                "", entry(line(None, self.link(need, need["title"])), line("trace-shortcut", "対象", *targets)),
                entry(need["reason"]), entry(need["approval"])))
        return table("waiver-list", ["省略・対象外", WAIVER_FIELDS["reason"], WAIVER_FIELDS["approval"]],
                     [38, 50, 12], body)

    # 件数

    def priority_table(self):
        body = []
        for key, label, total, counts in health.priority_counts(self.rows, self.findings, self.accepted):
            cells = [entry(f"{counts[k]}/{total}", style=None if counts[k] == total else "short")
                     for k in ("linked", "executed", "passed")]
            body.append(nodes.row("", entry(line(None, self.page("ledger", label, f"?priority={label}"))), *cells))
        made = table("priority-counts", ["優先度", "項目がある", "実行した", "合格した"], [25, 25, 25, 25], body)
        head = next(made.findall(nodes.thead))
        first = head[0].pop(0)
        first["morerows"] = 1
        spec, result = entry("テスト仕様", style="side-spec"), entry("テスト結果", style="side-result")
        result["morecols"] = 1
        head.insert(0, nodes.row("", first, spec, result))
        return made

    def model(self):
        return raw(model_figure(list(health.stages(self.rows, self.findings, self.accepted)),
                                self.rows, len(self.accepted)))

    # 監査用の全件表

    def trace(self):
        body = []
        verified = health.external_items(self.rows, self.findings)
        states = health.spec_states(self.rows, self.findings, self.accepted)
        findings = self.findings
        for spec in (n for n in self.rows.values() if n["type"] == "spec"):
            spid = spec["id"]
            chain = nodes.entry()
            for did in spec["designs_back"]:
                if did not in findings["links"]:
                    design = self.rows[did]
                    chain += line(None, self.link(design))
                    for iid in design["implements_back"]:
                        if iid not in findings["links"]:
                            chain += line(None, "→ ", self.link(self.rows[iid]))
                    if did in findings["chain"]:
                        chain += line("trace-issue", "実装に差分あり")
                    if did in findings["design_gap"]:
                        chain += line("trace-issue", "設計の直接検証なし")
            if not chain.children:
                chain += line("trace-issue", "対応設計なし")

            requirement = nodes.entry()
            if spid in findings["links"]:
                requirement += line("trace-issue", "要求リンク不備")
            else:
                req = self.rows[spec["specifies"][0]]
                requirement += line(None, self.link(req))
                if req["id"] in findings["req_gap"]:
                    requirement += line("trace-issue", "要求の直接検証なし")
                for sid in req["targets_back"]:
                    if self.rows[sid]["type"] == "unit_spec" and sid not in findings["links"]:
                        requirement += line("trace-shortcut", self.link(self.rows[sid], "単体 " + sid))

            # 同じ順に並べ、項目と結果を左右で対応させる。
            items = entry(*(line(None, self.link(item, self.number(item))) for item in verified[spid]))
            results = entry(*(line(None, *self.result(item)) for item in verified[spid]))
            if not verified[spid]:
                items += line("trace-issue", "直接リンクなし")
                results += line(None, "—")
            state = "合格" if states[spid]["passed"] else "要処置"
            body.append(nodes.row(
                "", requirement,
                entry(line(None, self.link(spec)), spec["title"],
                      line("trace-shortcut", f"変更 {self.changed(spid)}　", self.explore(spid))),
                entry(self.level(spid)), chain, items, results,
                ids=["trace-" + spid], classes=["priority-" + spec["priority"], "ok" if state == "合格" else "action"]))
        return table("trace-matrix", ["要求", "仕様", "優先度", "設計 → 実装", "外部テスト項目", "テスト結果"],
                     [15, 30, 8, 16, 11, 20], body)

    def result(self, item):
        result = self.accepted.get(item["id"])
        if result is None:
            return [nodes.inline("", "結果なし", classes=["trace-issue"])]
        stale = item["id"] in self.findings["stale"]
        verdict = "要再確認" if stale else VERDICTS[result["verdict"]]
        ok = not stale and result["verdict"] == "passed"
        return [self.link(result), " ", nodes.inline("", verdict, classes=[] if ok else ["trace-issue"])]

    # 変更の影響

    def change_summary(self):
        base = self.ledger["baseline"]
        compared = changes.compare(base["needs"], self.now)
        body = []
        for kind in ("req", "spec", "design", "impl", "test"):
            ids = [nid for nid, n in self.rows.items() if n["type"] == kind]
            since = len(compared.keys() & set(ids))
            after = [nid for nid in ids if self.now[nid] != self.ledger["tested"]["needs"].get(nid)]
            dates = [self.ledger["changed"][nid] for nid in ids if nid in self.ledger["changed"]]
            latest = "最終実行より後" if after else changes.moment(max(dates, key=changes.moment, default=""))
            body.append(nodes.row("", entry(KINDS[kind]), entry(f"{since}/{len(ids)}"), entry(latest),
                                  entry(f"{len(after)}件", style="short" if after else None)))
        return [
            line(None, f"比較の基準は前回の公開版 {base['commit']}（{changes.moment(base['date'])}）、"
                       f"全項目の最終実行は {self.tested()} である。日時は日本時間で示す。"),
            table("change-summary", ["工程", "基準版から変更", "最新の変更", "最終実行より後の変更"],
                  [22, 24, 28, 26], body),
        ]

    def impact(self):
        kinds = changes.compare(self.ledger["baseline"]["needs"], self.now)
        # 基準版の時点で既に古くなっていた変更も、再確認が済むまでは残す。
        for nid, kind in changes.compare(self.ledger["tested"]["needs"], self.now).items():
            kinds.setdefault(nid, kind)
        if not kinds:
            return [line(None, "基準版から変わった要求・仕様・設計・実装・テスト項目はない。再確認の対象もない。")]
        affected = defaultdict(list)
        for item in self.rows.values():
            if item["type"] == "test":
                for nid in kinds.keys() & changes.related(self.rows, item):
                    affected[nid].append(item)
        pending = self.ledger["tested"]["needs"]
        body = []
        for nid in sorted(kinds, key=lambda n: (self.now.get(n) == pending.get(n), self.rank(n), n)):
            need = self.rows.get(nid)
            stale = self.now.get(nid) != pending.get(nid)
            outdated = [item["id"] for item in sorted(affected[nid], key=self.number)
                        if item["id"] in self.findings["stale"]] if stale else []
            state = [line("trace-issue", "要再確認"), self.results(outdated)] if outdated else [
                line(None, "影響なし" if not affected[nid] else "再実行が必要" if stale else "再実行済み")]
            body.append(nodes.row(
                "", entry(line(None, self.link(need)), need["title"]) if need else entry(nid),
                entry(kinds[nid]), entry(self.changed(nid) if need else "—"),
                entry(self.numbers(affected[nid]) if affected[nid] else "なし"),
                entry(*state)))
        return [table("impact-list", ["対象", "変更", "最終変更", "影響するテスト項目", "テスト結果"],
                      [28, 9, 17, 21, 25], body)]

    # 影響範囲の探索

    def graph(self):
        """テスト項目には定義だけ、テスト結果には実行の記録だけを持たせる。"""
        faulty = {nid for _, nid, _ in self.problems["gap"]}
        parents = {"test": "verifies", "unit_result": "records", "external_result": "records"} | changes.UP
        adopted = {result["id"]: nid for nid, result in self.accepted.items()}
        found = {}
        for nid, need in self.rows.items():
            kind = need["type"]
            if kind not in KINDS or (kind in ("unit_result", "external_result") and nid not in adopted):
                continue
            node = {"kind": KINDS[kind], "label": self.number(need), "title": need["title"], "url": self.url(need),
                    "up": list(need[parents[kind]]) if kind in parents else [],
                    "note": "抜けあり" if nid in faulty else "", "order": self.number(need)}
            if kind == "test":
                views = [self.rows[vid]["title"] for vid in need["covers"] if vid in self.rows]
                node |= {"view": "・".join(views), "input": need["stimulus"],
                         "expected": expected_observations(self.app, need, None)}
            elif nid in adopted:
                item = self.rows[adopted[nid]]
                stale = item["id"] in self.findings["stale"]
                node |= {"title": f"対象 {self.number(item)} {item['title']}", "order": self.number(item), "verdict": VERDICTS[need["verdict"]],
                         "passed": need["verdict"] == "passed",
                         "fresh": self.findings["stale"].get(item["id"], "実行後の変更なし"), "stale": stale,
                         "run": changes.moment(need["run"]), "env": need["env"],
                         "version": f"ツール {need['tool_ver']}／仕様 {need['spec_rev']}"}
            found[nid] = node
        data = json.dumps(found, ensure_ascii=False).replace("<", "\\u003c")
        return [raw(
            '<div id="explorer"><p><label for="explore-start">起点</label>'
            '<select id="explore-start"></select>'
            '<label for="explore-range">表示する範囲</label><select id="explore-range">'
            '<option value="all">上流・下流のすべて</option><option value="1">隣の工程まで</option></select></p>'
            '<div id="explore-view" aria-live="polite"></div>'
            '<noscript>この探索には JavaScript を使う。全件は監査用の全件表で確認できる。</noscript></div>'
            f'<script type="application/json" id="explore-data">{data}</script>')]


def model_figure(stages, rows, results):
    """網羅の規則を1枚に描く。実線は必須、破線は任意の関係を示す。"""
    done = {(s.parent, s.child): s for s in stages}
    total = {kind: sum(n["type"] == kind for n in rows.values()) for kind in ("req", "spec", "design", "impl", "test")}
    shapes = []

    def box(x, y, height, label, count, side=""):
        shapes.append(f'<rect class="{side}" x="{x}" y="{y}" width="118" height="{height}" rx="4"/>'
                      f'<text x="{x + 59}" y="{y + height / 2 + 5}">{label} {count}</text>')

    def arrow(stage, path, x, y, prefix=""):
        style = "optional" if not stage.required else "short" if stage.done < stage.total else "met"
        gap = stage.total - stage.done
        text = "任意" if not stage.required else f"{stage.done}/{stage.total}" + (f" 不足{gap}" if gap else "")
        shapes.append(f'<path class="{style}" d="{path}" marker-end="url(#tim-arrow)"/>'
                      f'<text class="count {style}{" beside" if "v" in path else ""}" x="{x}" y="{y}">{prefix}{text}</text>')

    for index, (kind, label) in enumerate((("req", "要求"), ("spec", "仕様"), ("design", "設計"), ("impl", "実装"))):
        box(2, 2 + 76 * index, 44, label, total[kind])
    for index, pair in enumerate((("要求", "仕様"), ("仕様", "設計"), ("設計", "実装"))):
        arrow(done[pair], f"M61 {46 + 76 * index}v26", 72, 65 + 76 * index)
    box(240, 2, 196, "テスト項目", total["test"], "side-spec")
    arrow(done["要求", "外部テスト項目"], "M120 24h114", 178, 18, "外部 ")
    arrow(done["仕様", "外部テスト項目"], "M120 100h114", 178, 94, "外部 ")
    arrow(done["設計（要テスト）", "テスト項目"], "M120 168h114", 178, 162, "要テスト ")
    arrow(done["設計（任意）", "テスト項目"], "M120 186h114", 178, 204)
    box(240, 230, 44, "テスト結果", results, "side-result")
    arrow(done["テスト項目", "合格した結果"], "M299 198v26", 310, 217, "合格 ")
    spoken = "、".join(f"{s.parent}から{s.child} {s.done}/{s.total}{'' if s.required else '（任意）'}" for s in stages)
    return (
        '<figure class="trace-model"><svg viewBox="0 0 430 276" role="img" aria-labelledby="tim-title">'
        f'<title id="tim-title">網羅の規則と満たす数。{spoken}</title>'
        '<defs><marker id="tim-arrow" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="7" markerHeight="7" '
        'orient="auto"><path d="M0 0L8 4L0 8z"/></marker></defs>' + "".join(shapes) +
        '</svg><figcaption>実線は必須、破線は任意の関係。分数は規則を満たす数／対象の数。</figcaption></figure>')


# ページ内の空の container を、対応する内容で置き換える。
PARTS = {
    "coverage": {"verdict": Report.verdict, "actions": Report.actions, "waivers": Report.waivers,
                 "priority-table": Report.priority_table, "trace-rules": Report.model},
    "ledger": {"trace": Report.trace},
    "changes": {"change-summary-box": Report.change_summary, "impact": Report.impact},
    "explore": {"graph": Report.graph},
}


def fill(app, doctree, docname):
    if docname not in PARTS:
        return
    report = Report(app, docname)
    for box in list(doctree.findall(nodes.container)):
        for name, make in PARTS[docname].items():
            if name in box["classes"]:
                made = make(report)
                box.children.clear()
                box += made
