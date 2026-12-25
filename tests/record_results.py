"""標準ライブラリだけで題材ツールのテストを実行し、Sphinx-Needs 原稿へ変換する。"""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from test_tool import HAS_MATLAB, ITEMS, POSIX_PERMISSIONS, ExternalTests, UnitTests, read_expectations

DOCS = ROOT / "docs"
GROUPS = {
    UnitTests: ("単体テスト結果", "unit_result", "UR"),
    ExternalTests: ("外部テスト結果", "external_result", "ER"),
}
LABELS = {"passed": "合格", "failed": "不合格", "error": "実行エラー", "skipped": "未実施"}


def revision(files):
    """配布時の改行コードの違いを除いた内容の識別子。"""
    digest = sha256()
    for name in files:
        digest.update(name.encode() + b"\0")
        digest.update((ROOT / name).read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()[:12]


class Recorder(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.outcomes = {}

    def addSuccess(self, test):
        super().addSuccess(test)
        self.outcomes[test] = ("passed", "")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        # 本体の実行エラーを、後続の tearDown による未照合の指摘で上書きしない。
        self.outcomes.setdefault(test, ("failed", err[0].__name__))

    def addError(self, test, err):
        super().addError(test, err)
        self.outcomes[test] = ("error", err[0].__name__)

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.outcomes[test] = ("skipped", reason)


def render(scope, tests, outcomes):
    counts = Counter(status for status, _ in outcomes.values())
    route = "run.bat → main.py" if os.name == "nt" else "main.py を直接起動（バッチ相当）"
    lines = [
        "# テスト実行結果", "",
        " / ".join(f"**{title} {counts[key]}件**" for key, title in LABELS.items()), "",
        f"実行環境は `{scope['env']}`、実行回は `{scope['run']}`（UTC）です。",
        f"ツール版は `{scope['tool_ver']}`、仕様版は `{scope['spec_rev']}` です。", "",
        f"外部テストの経路は **{route}** です。変換には原則として Python スタブを使います。",
        "`TC_MATLAB` だけは MATLAB で `importSignals.m` を呼び出します。"
        "未実施の理由は各結果に記載しています。", "",
        "`python tests/record_results.py` が実行した unittest の結果です。"
        "ツール版はツール一式、仕様版は仕様原稿とテストコードの内容から算出します。", "",
        "```{needtable}", ':filter: type in ("unit_result", "external_result")',
        ':columns: id;records as "項目";type_name as "種別";verdict as "判定"', "```", "",
    ]
    for cls, (title, kind, prefix) in GROUPS.items():
        lines.extend([f"## {title}", ""])
        for test in tests:
            if type(test) is not cls:
                continue
            method = test.id().split(".")[-1]
            cid = method.removeprefix("test_")
            verdict, detail = outcomes[test]
            lines.extend([
                f"```{{{kind}}} {LABELS[verdict]} · {cid}",
                f":id: {prefix}_{cid.removeprefix('TC_')}", f":records: {cid}",
                *(f":{key}: {value}" for key, value in scope.items()),
                f":verdict: {verdict}", "", f"検証内容　{test.shortDescription()}", "",
                f"実行記録　`{cls.__name__}.{method}` → **{verdict}**"
                + (f"（{detail}）" if detail else ""), "```", "",
            ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="記録済みの版と現在のファイルを照合する")
    args = parser.parse_args()
    scope = {
        "tool_ver": revision(["tool/" + name for name in (
            "run.bat", "main.py", "config.ini", "signals.csv", "matlab_stub.py", "importSignals.m"
        )]),
        "spec_rev": revision([
            "docs/spec.md", "docs/items.md", "docs/matrix.py", "tests/test_tool.py",
            *(path.relative_to(ROOT).as_posix() for path in sorted((DOCS / "features").glob("*.md"))),
        ]),
        "env": (f"{platform.system()}-Python{platform.python_version()}-stub"
                + ("-matlab" if HAS_MATLAB else "-no-matlab")
                + ("" if POSIX_PERMISSIONS else "-no-posix-dac")),
        "run": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ"),
    }
    if args.check:
        recorded = json.loads((DOCS / "run_scope.json").read_text(encoding="utf-8"))
        if any(scope[key] != recorded[key] for key in ("tool_ver", "spec_rev")):
            raise SystemExit("記録後にツールまたは仕様が変わりました。テストを再実行してください。")
        print("実行記録とツール版・仕様版が一致")
        return 0
    tests = [test for cls in GROUPS for test in unittest.defaultTestLoader.loadTestsFromTestCase(cls)]
    ids = [test.id().split(".")[-1] for test in tests]
    if not ids or len(set(ids)) != len(ids) or not all(i.startswith("test_TC_") for i in ids):
        raise SystemExit("テスト項目 ID の欠落または重複")
    cases = set(read_expectations(ITEMS))
    methods = {name.removeprefix("test_") for name in ids}
    if cases != methods:
        raise SystemExit(f"項目とテストの ID が一致しません {sorted(cases ^ methods)}")
    result = unittest.TextTestRunner(verbosity=2, resultclass=Recorder).run(unittest.TestSuite(tests))
    if set(result.outcomes) != set(tests):
        raise SystemExit("全テストの判定を取得できませんでした")
    # 結果と採用する実行回を分離し、取り込み途中の版を合格にしない。
    (DOCS / "results.md").write_text(render(scope, tests, result.outcomes), encoding="utf-8")
    (DOCS / "run_scope.json").write_text(json.dumps(scope, indent=2) + "\n", encoding="utf-8")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
