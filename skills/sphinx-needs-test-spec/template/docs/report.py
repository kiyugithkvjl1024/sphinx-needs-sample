"""実行結果（JUnit XML）から、テスト仕様書のベース Ver ごとにテスト報告書を作る。

python docs/report.py _build/junit.xml [実行環境]

別の端末で実行した結果を取り込むときは、実行環境を文字で指定する。
"""

from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

import audit
from tables import SETTINGS, build, common_settings, escape, markdown, order, spread

DOCS = Path(__file__).resolve().parent
RESULT = re.compile(r"^```\{(?:unit|external)_result\}.*?^```\n+", re.M | re.S)


def read_needs():
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([sys.executable, "-m", "sphinx", "-q", "-b", "needs", DOCS, folder], check=True)
        data = json.loads((Path(folder) / "needs.json").read_text(encoding="utf-8"))
    return data["versions"][data["current_version"]]["needs"]


def read_junit(path):
    """実行日時と、テスト名に ID を含む項目の結果を読む。"""
    root = ElementTree.parse(path).getroot()
    started = next((suite.get("timestamp") for suite in root.iter("testsuite") if suite.get("timestamp")), None)
    moment = datetime.fromisoformat(started) if started else datetime.now()
    results = {}
    for case in root.iter("testcase"):
        if not (found := re.search(r"TC_[A-Z0-9_]+", case.get("name"))):
            continue
        if found[0] in results:
            raise SystemExit(f"{found[0]} の結果が重複している")
        tags = {"failure": "failed", "error": "error", "skipped": "skipped"}
        results[found[0]] = next((verdict for tag, verdict in tags.items() if case.find(tag) is not None), "passed")
    return moment.astimezone().isoformat(sep=" ", timespec="minutes"), results


def record(needs, results):
    """以前の結果を外し、今回の結果を need と同じ形で加える。"""
    scope = audit.current_scope()
    kept = {nid: need for nid, need in needs.items() if not need["type"].endswith("_result")}
    broken = [f"{nid} {message}" for nid, need in kept.items()
              if need["type"] in audit.PARENTS and (message := audit.check_link(kept, need))]
    if broken:
        raise SystemExit("\n".join(["リンクを直してから報告書を作る", *broken]))
    if unknown := results.keys() - {need["id"] for need in audit.of(kept, "test")}:
        raise SystemExit(f"原稿にない項目の結果がある {'・'.join(sorted(unknown))}")
    for cid, verdict in results.items():
        unit = audit.test_spec(kept, kept[cid])["type"] == "unit_spec"
        nid = ("UR_" if unit else "ER_") + cid.removeprefix("TC_")
        kept[nid] = {"id": nid, "type": "unit_result" if unit else "external_result", "records": [cid],
                     "verdict": verdict, **scope}
    return kept


def cover(needs, moment, environment):
    scope = audit.current_scope()
    counts = {kind: Counter(audit.outcome(needs, item)[0] for item in audit.of(needs, "test")
                            if audit.test_spec(needs, item)["type"] == kind) for kind in ("unit_spec", "external_spec")}
    total = sum(counts.values(), Counter())
    omitted = sum(bool(waiver["omits"]) for waiver in audit.of(needs, "waiver"))
    return [
        ["項目", "内容"],
        ["区分", "現行版"],
        ["土台のテスト仕様書 Ver", scope["spec_rev"]],
        ["テスト対象 Ver", scope["tool_ver"]],
        ["テスト方針", SETTINGS["report"]["policy"]],
        ["テスト範囲", f"{SETTINGS['report']['scope']}単体テスト {counts['unit_spec'].total()}件、"
                       f"外部テスト {counts['external_spec'].total()}件。組み合わせの省略 {omitted}件。"],
        ["実行日時", moment],
        ["実行環境", environment],
        ["結果", "、".join(f"{label} {total[label]}件" for label in (*audit.LABELS.values(), "対象外"))],
    ]


def section_lines(needs, view, common):
    """テスト仕様書の1節を写し、項目表に実行結果の3列を加える。"""
    section = build(needs, view["id"])
    rows = [list(row) for row in section.cases]
    rows[0] += spread("実行結果", range(3))
    rows[1] += ["結果", "対象外の理由", "テスト対象 Ver"]
    results = {need["records"][0]: need for need in needs.values() if need["type"].endswith("_result")}
    for row, item in zip(rows[2:], section.items):
        label, reason = audit.outcome(needs, item)
        result = results.get(item["id"])
        row[0] = f"{{need}}`{item['case_no']} <{item['id']}>`"
        # 項目の「テスト結果」から移動してくる位置。
        anchor = f'<a id="{result["id"]}"></a>' if result else ""
        row += [anchor + label, reason or "—",
                result["tool_ver"] if result and label != "対象外" else "—"]
    conditions = list(map(escape, section.conditions))
    if any("—" in row[1:-3] for row in rows[2:]):
        conditions.insert(0, f"{{ref}}`共通設定 <{common}>`")
    notes = [("共通の条件", conditions), ("共通の期待値", list(map(escape, section.expectations)))]
    return [
        f"### {view['title']}",
        f"**テスト目的**　{escape(view['purpose'])}",
        f"**テスト内容**　{view['content'].strip()}",
        "#### 観点表", *([f"**選定方針**　{escape(view['policy'])}"] if view["policy"] else []),
        markdown(section.matrix), f"**選定理由**　{escape(view['reason'])}",
        "#### 項目表", *(f"**{label}**　{' ／ '.join(values)}" for label, values in notes if values),
        markdown(rows, ready=(0, len(rows[0]) - 3)),
    ]


def render(needs, moment, environment):
    scope = audit.current_scope()
    common = f"report-{scope['spec_rev']}-common"
    blocks = ["---\norphan: true\n---", f"# テスト報告書（ベース Ver {scope['spec_rev']}）",
              "## 表紙", markdown(cover(needs, moment, environment)), f"({common})=\n## 共通設定", common_settings()]
    items = sorted(audit.of(needs, "test"), key=lambda item: (not item["case_no"].startswith("U"), order(item)))
    views = {item["covers"][0]: item for item in items}
    opened = None
    for vid in dict.fromkeys(item["covers"][0] for item in items):
        spec = audit.test_spec(needs, views[vid])
        if spec["id"] != opened:
            opened = spec["id"]
            level = "単体テスト" if spec["type"] == "unit_spec" else "外部テスト"
            blocks.append(f"## {views[vid]['case_no'].partition('-')[0]}　{spec['title']}（{level}）")
        blocks += section_lines(needs, needs[vid], common)
    blocks += ["## 関連文書", "- {doc}`テスト報告書の一覧 <report>`\n- {doc}`テスト仕様書（現行版） <index>`"]
    for need in needs.values():
        if need["type"].endswith("_result"):
            fields = {"id": need["id"], "records": need["records"][0], "verdict": need["verdict"], **scope}
            blocks.append("\n".join([f"```{{{need['type']}}} {audit.LABELS[need['verdict']]}",
                                     *(f":{key}: {value}" for key, value in fields.items()), ":hide:", "```"]))
    return "\n\n".join(blocks) + "\n"


def freeze(text):
    """現行の need とのリンクを外し、過去版を文字だけの記録にする。"""
    text = RESULT.sub("", text)
    text = re.sub(r"\{need\}`(.+?) <\w+>`", r"\1", text)
    text = re.sub(r'<a id="\w+"></a>', "", text)
    return text.replace("| 区分 | 現行版 |", "| 区分 | 過去版 |").rstrip("\n") + "\n"


def index(books):
    """表紙を正本として、現行版と過去版の一覧を作る。"""
    fields = ("テスト対象 Ver", "実行日時", "結果", "区分")
    rows = []
    for name, text in books.items():
        found = {key: re.search(rf"^\| {key} \| (.+) \|$", text, re.M)[1] for key in fields}
        rows.append([f"{{doc}}`{name.removeprefix('report_')} <{name}>`", *found.values()])
    rows.sort(key=lambda row: (row[-1] == "現行版", row[2]), reverse=True)
    listing = markdown([["土台のテスト仕様書 Ver", *fields], *rows], ready=range(len(fields) + 1))
    return "\n\n".join([
        "---\norphan: true\n---", f"# {SETTINGS['report']['title']}", "## 版別一覧", listing,
        "## 関連文書", "{doc}`テスト仕様書 <index>`", "```{toctree}\n:hidden:\n\n" + "\n".join(books) + "\n```",
    ]) + "\n"


def main():
    moment, results = read_junit(sys.argv[1])
    environment = sys.argv[2] if len(sys.argv) > 2 else f"{platform.system()}、Python {platform.python_version()}"
    needs = record(read_needs(), results)
    name = f"report_{audit.current_scope()['spec_rev']}"
    books = {path.stem: path.read_text(encoding="utf-8") for path in sorted(DOCS.glob("report_*.md"))}
    previous = {key for key, text in books.items() if RESULT.search(text)}
    if name in books.keys() - previous:
        raise SystemExit(f"過去版 {name} は上書きしない")
    books = {key: freeze(text) for key, text in books.items() if key != name}
    books[name] = render(needs, moment, environment)
    for key, text in books.items():
        (DOCS / f"{key}.md").write_text(text, encoding="utf-8")
    (DOCS / "report.md").write_text(index(books), encoding="utf-8")
    print(f"docs/{name}.md")


if __name__ == "__main__":
    main()
