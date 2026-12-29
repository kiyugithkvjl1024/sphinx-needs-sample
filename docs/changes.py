"""原稿とツールの内容を項目 ID ごとに識別し、基準版・最終合格時点からの変更を求める。"""

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

DOCS = Path(__file__).resolve().parent
LEDGER = DOCS / "change_ledger.json"
JST = timezone(timedelta(hours=9))

UPSTREAM = ("docs/requirements.md", "docs/spec.md", "docs/design.md", "docs/implementation.md")
SOURCES = (*UPSTREAM, "docs/items.md", "docs/features", "tool")
TRACKED = ("req", "spec", "design", "impl", "unit_spec", "external_spec", "test_view", "test")
BLOCK = re.compile(r"^```\{(" + "|".join(TRACKED) + r")\} .*?^```$", re.MULTILINE | re.DOTALL)
# 優先度は確認の順番を決める分類であり、変えても合格の根拠は失われない。
IGNORED = re.compile(r"^:priority:.*\n", re.MULTILINE)


def digest(*parts):
    value = sha256()
    for part in parts:
        value.update(part + b"\0")
    return value.hexdigest()[:12]


def fingerprints(read, names):
    """原稿のブロックを識別する。実装はリンク先のツールの中身も含める。"""
    found = {}
    for name in names:
        if not name.endswith(".md"):
            continue
        for block in BLOCK.finditer(read(name).decode("utf-8").replace("\r\n", "\n")):
            text = IGNORED.sub("", block[0])
            nid = re.search(r"^:id: (\S+)$", text, re.MULTILINE)[1]
            files = [path for path in re.findall(r"<\.\./(tool/[^>]+)>", text) if path in names]
            found[nid] = digest(text.encode(), *(read(path).replace(b"\r\n", b"\n") for path in files))
    return found


def current(root=DOCS.parent):
    names = [
        path.relative_to(root).as_posix()
        for source in SOURCES for path in sorted([root / source, *(root / source).glob("*")])
        if path.is_file()
    ]
    return fingerprints(lambda name: (root / name).read_bytes(), names)


def git(*args, root=DOCS.parent):
    return subprocess.run(["git", *args], cwd=root, check=True, stdout=subprocess.PIPE).stdout


def last_changes(now):
    """Git の履歴を古い順にたどり、内容が最後に変わったコミット日時を ID ごとに返す。"""
    dates, before = {}, {}
    log = git("log", "--reverse", "--format=%H %cI", "--", *SOURCES).decode().split("\n")
    for commit, date in (line.split(" ") for line in log if line):
        names = git("ls-tree", "-r", "--name-only", commit, "--", *SOURCES).decode().splitlines()
        after = fingerprints(lambda name: git("show", f"{commit}:{name}"), names)
        dates.update({nid: date for nid, value in after.items() if before.get(nid) != value})
        before = after
    # 未コミットの変更には記録した日時を使う。
    present = current()
    dates.update({nid: now for nid, value in present.items() if before.get(nid) != value})
    return {nid: dates[nid] for nid in sorted(present)}


def load():
    return json.loads(LEDGER.read_text(encoding="utf-8"))


def save(**fields):
    data = (load() if LEDGER.exists() else {}) | fields
    LEDGER.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def record_run(run, needs):
    """全項目の実行を始めた時点の内容を残す。以後の差分が「合格後の変更」になる。"""
    now = datetime.now(JST).isoformat(timespec="seconds")
    save(tested={"run": run, "needs": needs}, changed=last_changes(now))


def record_baseline(revision):
    """基準版を一時フォルダに展開し、その版自身の監査で抜けの一覧も残す。"""
    commit, date = git("show", "-s", "--format=%h %cI", revision).decode().split()
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        with tarfile.open(fileobj=io.BytesIO(git("archive", commit))) as archive:
            archive.extractall(root, filter="data")
        subprocess.run([sys.executable, "-m", "sphinx", "-q", "-b", "needs", "docs", "out"],
                       cwd=root, check=True)
        script = (
            "import json, sys; sys.path.insert(0, 'docs'); from audit_cases import audit; "
            "data = json.load(open('out/needs.json', encoding='utf-8')); "
            "needs = data['versions'][data['current_version']]['needs']; "
            "print(json.dumps(audit(needs.values())[1]))"
        )
        findings = json.loads(subprocess.run(
            [sys.executable, "-c", script], cwd=root, check=True, stdout=subprocess.PIPE).stdout)
        save(baseline={"commit": commit, "date": date, "gaps": gap_keys(findings),
                       "needs": current(root)})


# 他の指摘から機械的に決まる分類は、件数に重ねて数えない。
DERIVED = {"open", "pending"}


def gap_keys(findings):
    return sorted(f"{category}:{nid}" for category, group in findings.items()
                  if category not in DERIVED for nid in group)


def compare(before, after):
    """追加・変更・削除を ID ごとに返す。"""
    kinds = {}
    for nid in sorted(before.keys() | after.keys()):
        if before.get(nid) != after.get(nid):
            kinds[nid] = "追加" if nid not in before else "削除" if nid not in after else "変更"
    return kinds


UP = {"spec": "specifies", "design": "designs", "impl": "implements"}


def related(rows, item):
    """項目の合格を支える ID。検証対象とその上流・下流、所属する観点を含む。"""
    children = {}
    for nid, node in rows.items():
        for pid in node[UP[node["type"]]] if node["type"] in UP else ():
            children.setdefault(pid, []).append(nid)

    def walk(start, step):
        seen, queue = set(), list(start)
        while queue:
            nid = queue.pop()
            if nid in rows and nid not in seen:
                seen.add(nid)
                queue += step(nid)
        return seen

    targets = item["verifies"]
    up = walk(targets, lambda nid: rows[nid][UP[rows[nid]["type"]]] if rows[nid]["type"] in UP else ())
    down = walk(targets, lambda nid: children.get(nid, ()))
    return {item["id"], *item["covers"], *item["checks"]} | up | down


def moment(value):
    """コミット日時と実行回を、日本時間の同じ書式にそろえる。"""
    if not value:
        return "—"
    if value.endswith("Z"):
        date = datetime.strptime(value, "%Y%m%dT%H%M%S.%fZ").replace(tzinfo=timezone.utc)
    else:
        date = datetime.fromisoformat(value)
    return date.astimezone(JST).strftime("%Y-%m-%d %H:%M")


def main():
    parser = argparse.ArgumentParser(description="比較の基準にする版を記録する")
    parser.add_argument("--baseline", required=True, metavar="REV", help="前回公開したコミット")
    record_baseline(parser.parse_args().baseline)
    print(f"基準版を記録 {load()['baseline']['commit']}")


if __name__ == "__main__":
    main()
