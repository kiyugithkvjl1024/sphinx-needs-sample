"""結果の取り込みと監査が不備を検出できることを、一時コピーに不備を1つずつ入れて確かめる（負試験）。

python docs/negative.py _build/junit.xml

監査の指摘がなくなってから流す。元の原稿と報告書は変えない。見逃した不備があれば終了コード1で終わる。
"""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

import audit
from tables import SETTINGS


def ignored(folder, names):
    """原稿の複製に要らない、履歴・仮想環境・生成物のフォルダ。隠しファイルは、版の対象になりうるので残す。"""
    return {name for name in names if Path(folder, name).is_dir()
            and (name.startswith(".") or name in ("_build", "__pycache__", "node_modules", "venv"))}


def run(work, *command):
    """コピーの中で実行し、終了コードと出力を返す。"""
    done = subprocess.run([sys.executable, *command], cwd=work, env={**os.environ, "PYTHONUTF8": "1"},
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
    return done.returncode, done.stdout


def import_results(work):
    return run(work, "docs/report.py", "junit.xml", "負試験")


def inspect(work):
    """コピーを監査し、確認の名前ごとに指摘を集める。"""
    code, log = run(work, "-m", "sphinx", "-q", "-E", "-b", "needs", "docs", "needs")
    if code:
        raise SystemExit(log)
    findings = {}
    for line in run(work, "docs/audit.py", "needs/needs.json")[1].splitlines()[1:]:
        if line.startswith("  "):
            findings[name].append(line.strip())
        else:
            name = line.rpartition(" ")[0]
            findings[name] = []
    return {name: messages for name, messages in findings.items() if messages}


def reports(work):
    return {path.name: path.read_bytes() for path in (work / "docs").glob("report*.md")}


def refused(work, *reasons):
    """取り込みを断り、理由だけを示し、報告書を変えないこと。"""
    before = reports(work)
    code, log = import_results(work)
    shown = [line.strip() for line in log.splitlines() if line.startswith("  ")]
    return code != 0 and shown == list(reasons) and reports(work) == before, log


def outdated(work, kind, key, label):
    """結果を得た後に、版の対象ファイルを1つ変える。末尾の改行は、どの形式でも内容の意味を変えない。"""
    path = sorted(work.glob(SETTINGS["files"][kind][0]))[0]
    path.write_bytes(path.read_bytes() + b"\n")
    current = json.loads(run(work, "docs/audit.py", "--scope")[1])[key]
    return refused(work, f"{label} 実行時 {audit.current_scope()[key]}、現在 {current}")


def unrecorded(work):
    """項目 ID と合否だけが残り、どの版の結果か分からない XML にする。"""
    tree = ElementTree.parse(work / "junit.xml")
    for properties in tree.iter("properties"):
        for entry in list(properties):
            if entry.get("name") in audit.current_scope():
                properties.remove(entry)
    tree.write(work / "junit.xml", encoding="utf-8")
    scope = audit.current_scope()
    return refused(work, f"土台のテスト仕様書 Ver 実行時 記録なし、現在 {scope['spec_rev']}",
                   f"テスト対象 Ver 実行時 記録なし、現在 {scope['tool_ver']}")


def unverified(work, needs):
    """直接検証する項目が最も少ない仕様を選び、そのリンクをすべて、同じ要求へのリンクに置き換える。"""
    spec, items = min(
        ((spec, items) for spec in audit.of(needs, "spec") if not audit.approved(needs, spec["id"])
         and (items := audit.direct_items(needs, spec["id"], external=True))), key=lambda pair: len(pair[1]))
    for item in items:
        targets = audit.test_spec(needs, item)["targets"]
        parent = next(nid for nid in spec["specifies"] if nid in targets)
        links = dict.fromkeys(parent if nid == spec["id"] else nid for nid in item["verifies"])
        path = work / "docs" / (item["docname"] + item["doctype"])
        text = path.read_text(encoding="utf-8")
        start = text.index(f":id: {item['id']}\n")
        start, end = text.rindex("```{test}", 0, start), text.index("\n```", start)
        block = re.sub(r"^:verifies: .*$", f":verifies: {', '.join(links)}", text[start:end], flags=re.M)
        path.write_text(text[:start] + block + text[end:], encoding="utf-8")
    findings = inspect(work)
    # 原稿を変えたので、結果はリンクと関係なくすべて要再実行になる。終了コードでは検出を確かめられない。
    findings.pop("実行結果", None)
    log = [f"{'・'.join(item['case_no'] for item in items)} から {spec['id']} を外した",
           *(f"{name} {message}" for name, messages in findings.items() for message in messages)]
    return findings == {"仕様の外部テスト": [f"{spec['id']} 外部テスト項目がない"]}, "\n".join(f"  {line}" for line in log)


def main():
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder) / "base"
        shutil.copytree(audit.ROOT, base, ignore=ignored)
        shutil.copy(sys.argv[1], base / "junit.xml")
        code, log = import_results(base)
        if code or (findings := inspect(base)):
            raise SystemExit(f"監査の指摘がなくなってから流す\n{log if code else findings}")
        data = json.loads((base / "needs/needs.json").read_text(encoding="utf-8"))
        needs = data["versions"][data["current_version"]]["needs"]
        missed = False
        for number, (title, check, *arguments) in enumerate((
            ("テスト仕様書を変える前の結果", outdated, "spec", "spec_rev", "土台のテスト仕様書 Ver"),
            ("テスト対象を変える前の結果", outdated, "tool", "tool_ver", "テスト対象 Ver"),
            ("版の記録がない結果", unrecorded),
            ("仕様を直接検証する最後のリンクの欠落", unverified, needs),
        )):
            work = Path(folder) / str(number)
            shutil.copytree(base, work)
            detected, log = check(work, *arguments)
            print(f"{'検出した' if detected else '見逃した'}　{title}\n{log.rstrip()}")
            missed |= not detected
    return missed


if __name__ == "__main__":
    sys.exit(main())
