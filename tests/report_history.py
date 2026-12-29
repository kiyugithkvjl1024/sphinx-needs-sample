"""改版時に旧版を固定する。当時の表の値は、原稿が変わる前の実行時に保存する。"""

import json
import re

from case_defaults import DEFAULTS
from matrix import AXES, EXPECTATIONS, PLAN
from rationale import DECISIONS, Decision, omission_reason, row_note
from viewpoints import (KEY_LEGENDS, LABELS, condition_notes, expectation_notes, item_columns,
                        item_value, matrix_groups)


def replace_generated(text, name, block):
    """指定されたマーカー間だけを置き換える。"""
    start = f"<!-- record_results:{name}-start -->\n"
    end = f"<!-- record_results:{name}-end -->"
    if text.count(start.strip()) != 1 or text.count(end) != 1 or start not in text:
        raise ValueError(f"{name} の生成マーカーが欠落または重複している")
    before, _, remaining = text.partition(start)
    _, found, after = remaining.partition(end)
    if not found:
        raise ValueError(f"{name} の生成マーカーの順序が逆になっている")
    return before + start + "\n" + block.strip("\n") + "\n\n" + end + after


def book_name(rev):
    if not re.fullmatch(r"[0-9a-f]{12}", rev):
        raise ValueError(f"不正なベース Ver {rev!r}")
    return f"report_{rev}"


def table(headers, rows):
    def line(cells):
        return "| " + " | ".join(str(v).replace("|", r"\|") for v in cells) + " |"

    return "\n".join([line(headers), line(["---"] * len(headers)), *map(line, rows)])


def snapshot(docs, scope, cases, verdicts):
    """保存時の版で共通値・判定・省略理由を解決する。過去版の表示には現行の PLAN を使わない。"""
    waivers, exclusions = [], {}
    for title, body in re.findall(r'^```\{waiver\} (.+?)\n([\s\S]*?)^```$',
                                  (docs / "omissions.md").read_text(encoding="utf-8"), re.M):
        fields = dict(re.findall(r"^:(\w+): (.+)$", body, re.M))
        targets = fields["waives"].split(", ")
        reason = omission_reason(None, dict(fields, waives=targets), None)
        waivers.append([fields["id"], title, fields["waives"], reason, fields["approval"]])
        if fields["approval"].startswith("承認済み") and reason:
            for target in targets:
                exclusions.setdefault(target, []).append(reason)
    blocks = {"waivers": table(["ID", "対象外・省略項目", "対象", "理由", "承認"], waivers)}
    for features in PLAN.values():
        for sid, feature in features.items():
            for vid, section in feature.sections.items():
                group = sorted((item for item in cases.values() if item["covers"] == vid),
                               key=lambda item: item["case_no"])
                marks = []
                for axis, values in matrix_groups(vid, section, group).items():
                    for value, selected in values.items():
                        marks.append([axis, value, *("○" if x else "" for x in selected),
                                      row_note(vid, axis, value)])
                matrix = table(["観点", "値", *(i["case_no"] for i in group), "補足"], marks)
                why = DECISIONS.get(vid, Decision()).why.strip()
                blocks["review-matrix:" + vid] = matrix + ("\n\n**選定理由**　" + why if why else "")
                inputs = list(section.axes)
                outputs = item_columns(sid, group)
                notes = []
                conditions = list(condition_notes(sid, group))
                if vid in KEY_LEGENDS:
                    conditions.append(KEY_LEGENDS[vid])
                for label, values in (("共通の条件", conditions),
                                      ("共通の期待値", list(expectation_notes(sid, group)))):
                    if values:
                        notes.append(f"**{label}**　" + " ／ ".join(values))
                headers = ["No.", *(AXES[key][0] for key in inputs),
                           *(LABELS.get(k) or EXPECTATIONS[sid][k] for k in outputs),
                           "結果", "対象外の理由", "テスト対象 Ver"]
                rows = []
                for item in group:
                    cid = item["id"]
                    verdict = verdicts[cid]
                    reason = " / ".join(exclusions.get(cid, [])) if verdict == "未実施" else ""
                    rows.append([item["case_no"], *(item[k] for k in inputs),
                                 *(item_value(item, k) for k in outputs),
                                 "対象外" if reason else verdict, reason or "—", scope["tool_ver"]])
                blocks["report-items:" + vid] = "\n\n".join(["**項目表**", *notes, table(headers, rows)])
    return {"scope": scope, "defaults": DEFAULTS, "tables": blocks}


def freeze(text, saved):
    """旧版の ID は本文として保存し、現行の need や網羅性に混入させない。"""
    tables = saved["tables"].copy()
    records = re.findall(r"^```\{(?:unit|external)_result\} .*?\n:id: (\w+)\n:records: (\w+).*?"
                         r"^:verdict: (\w+)\n\n(.*?)^```$", text, re.M | re.S)
    if not records or len(records) != len({cid for _, cid, _, _ in records}):
        raise ValueError("旧版の実行記録がないか、項目が重複している")
    for key, value in saved["scope"].items():
        if text.count(f":{key}: {value}\n") != len(records):
            raise ValueError(f"旧版の結果と記録した実行条件が不一致 {key}")
    summary = table(["ID", "項目", "判定", "テスト対象 Ver"], [
        [rid, cid, verdict, saved["scope"]["tool_ver"]] for rid, cid, verdict, _ in records
    ])

    def replace(match):
        directive = match[0]
        if 'type == "waiver"' in directive:
            return tables.pop("waivers")
        if "unit_result" in directive:
            return summary
        role = re.search(r"^:class: (.+)$", directive, re.M)[1]
        vid = re.search(r"matrix\.select\(\w+,(\w+)\)", directive)[1]
        return tables.pop(role + ":" + vid)

    text = re.sub(r"^```\{needtable\}\n.*?^```$", replace, text, flags=re.M | re.S)
    if tables:
        raise ValueError(f"旧版に未収録の表 {list(tables)}")
    # 短い見出しには含めない記録 ID と項目 ID も、過去版の本文に残す。
    text = re.sub(r"^```\{(?:unit|external)_result\} .*?\n:id: (\w+)\n:records: (\w+)\n.*?\n\n(.*?)^```$",
                  r"記録 ID　`\1` → `\2`\n\n\3", text, flags=re.M | re.S)
    text = re.sub(r"\{need\}`(\w+) <\w+>`", r"`\1`", text)
    text = re.sub(r"{{ defaults\.(\w+) }}", lambda m: saved["defaults"][m[1]], text)
    text = text.replace("現行版（版別一覧", "過去版（版別一覧")
    text = text.replace("## 表紙シート\n", "## 表紙シート\n\n過去版の記録である。表と実行結果は記録時点の値であり、別文書へのリンクは現行版を指す。\n")
    return text


def index_text(template, books):
    """表紙を正本として、現行版の案内・版別一覧・目次をまとめて作る。"""
    rows = []
    for name, text in books.items():
        fields = dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", text, re.M))
        spec, tool, run = (fields[key].split("`")[1] for key in
                           ("土台のテスト仕様書 Ver", "テスト対象 Ver", "実行回（UTC）"))
        if name != book_name(spec):
            raise ValueError(f"{name} と表紙のベース Ver が不一致")
        current = not rows
        if current:
            latest = (f"- **現行のテスト報告書**: {{doc}}`{name}`\n"
                      f"- **土台のテスト仕様書 Ver**: `{spec}`（上位文書: {{doc}}`index`）\n"
                      f"- **テスト対象 Ver**: `{tool}`\n- **実行回（UTC）**: `{run}`\n"
                      f"- **結果サマリ**: {fields['結果サマリ']}")
        rows.append([f"{{doc}}`{name}`", f"`{spec}`", f"`{tool}`", f"`{run}`",
                     fields["結果サマリ"].split("（")[0].replace("**", ""), "現行版" if current else "過去版"])
    content = replace_generated(template, "latest", latest)
    listing = table(
        ["テスト報告書", "土台のテスト仕様書 Ver", "テスト対象 Ver", "実行回（UTC）", "結果サマリ", "区分"], rows)
    content = replace_generated(content, "index", "```{table}\n:class: upstream-list\n\n" + listing + "\n```")
    return replace_generated(content, "toc", "```{toctree}\n:hidden:\n\n" + "\n".join(books) + "\n```")


def read_books(docs, recorded):
    current = book_name(recorded["spec_rev"])
    paths = sorted(docs.glob("report_*.md"))
    books = {path.stem: path.read_text(encoding="utf-8") for path in paths}
    index = (docs / "report.md").read_text(encoding="utf-8")
    if set(re.findall(r"^report_[0-9a-f]{12}$", index, re.M)) != books.keys():
        raise ValueError("版別一覧の目次と報告書ファイルが不一致")
    active = books.pop(current)
    saved = json.loads((docs / "report_snapshot.json").read_bytes())
    if saved["scope"] != recorded:
        raise ValueError("版固定用の表と採用した実行回が不一致")
    if any("```{needtable}" in text or "_result}" in text for text in books.values()):
        raise ValueError("未固定の過去版がある")
    return active, saved, dict(sorted(books.items(), key=lambda x: run(x[1]), reverse=True))


def update_books(docs, recorded, scope, cases, verdicts, render):
    active, saved, past = read_books(docs, recorded)
    old, new = book_name(recorded["spec_rev"]), book_name(scope["spec_rev"])
    if new in past:
        raise ValueError(f"過去版 {new} への上書きはできない")
    current = render(active.replace(recorded["spec_rev"], scope["spec_rev"]))
    if old != new:
        past = {old: freeze(active, saved), **past}
    frozen = snapshot(docs, scope, cases, verdicts)
    index = (docs / "report.md").read_text(encoding="utf-8")
    listing = index_text(index, {new: current, **past})
    # 旧版を書き換える前に新規ページの作成を確定する。既存の別版には書かない。
    with (docs / f"{new}.md").open("x" if old != new else "w", encoding="utf-8") as page:
        page.write(current)
    if old != new:
        (docs / f"{old}.md").write_text(past[old], encoding="utf-8")
    (docs / "report.md").write_text(listing, encoding="utf-8")
    (docs / "report_snapshot.json").write_text(json.dumps(frozen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run(text):
    return re.search(r"^\| 実行回（UTC） \| `([^`]+)`", text, re.M)[1]


def check_books(docs, recorded, cases, labels):
    active, saved, past = read_books(docs, recorded)
    name = book_name(recorded["spec_rev"])
    index = (docs / "report.md").read_text(encoding="utf-8")
    if index_text(index, {name: active, **past}) != index:
        raise ValueError("報告書一覧と版別の表紙が不一致")
    for label, key in (("土台のテスト仕様書 Ver", "spec_rev"), ("テスト対象 Ver", "tool_ver"),
                       ("実行回（UTC）", "run"), ("実行環境", "env")):
        if f"| {label} | `{recorded[key]}`" not in active:
            raise ValueError(f"報告書の表紙と実行条件が不一致 {label}")
    verdicts = {}
    for block in re.findall(r"^```\{(?:unit|external)_result\} .*?^```$", active, re.S | re.M):
        fields = dict(re.findall(r"^:(\w+): (.+)$", block, re.M))
        cid = fields["records"]
        if cid in verdicts or any(fields[k] != v for k, v in recorded.items()):
            raise ValueError(f"結果の重複または実行条件の不一致 {cid}")
        verdicts[cid] = labels[fields["verdict"]]
    if verdicts.keys() != cases.keys() or snapshot(docs, recorded, cases, verdicts) != saved:
        raise ValueError("現行のテスト項目・結果と版固定用の表が不一致")
