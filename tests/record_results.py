"""標準ライブラリだけで題材ツールのテストを実行し、Sphinx-Needs 原稿へ変換する。"""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "docs")]
import changes
from report_history import check_books, replace_generated, update_books
from test_tool import ITEMS, ExternalTests, UnitTests, read_cases

DOCS = ROOT / "docs"
GROUPS = {
    UnitTests: ("単体テスト", "unit_result", "UR"),
    ExternalTests: ("外部テスト", "external_result", "ER"),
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


def result_summary(outcomes):
    counts = Counter(status for status, _ in outcomes.values())
    return " / ".join(f"**{label} {counts[key]}件**" for key, label in LABELS.items())


def render(scope, tests, outcomes, template):
    groups = {cls: [test for test in tests if type(test) is cls] for cls in GROUPS}
    units = len(groups[UnitTests])
    externals = len(groups[ExternalTests])
    cover = [
        "| 項目 | 内容 |",
        "|---|---|",
        f"| 文書名 | 四則演算モデル生成ツールのテスト報告書（ベーステスト仕様書 Ver: `{scope['spec_rev']}`） |",
        "| 版区分 | 現行版（版別一覧・過去版アーカイブは {doc}`report` を参照） |",
        "| 上位文書（テスト仕様書） | {doc}`index`（単体テスト仕様 U1〜U3・外部テスト仕様 E1〜E4・テスト項目一覧 {doc}`items`） |",
        f"| 土台のテスト仕様書 Ver | `{scope['spec_rev']}`（仕様原稿・テストコードから算出する `spec_rev`） |",
        f"| テスト対象 Ver | `{scope['tool_ver']}`（ツール一式から算出する `tool_ver`） |",
        f"| 実行回（UTC） | `{scope['run']}` |",
        f"| 実行環境 | `{scope['env']}` |",
        f"| 結果サマリ | {result_summary(outcomes)}（単体 {units}件・外部 {externals}件） |",
    ]
    lines = [
        ":::::{dropdown} 6. 実行結果レコード", "",
        f"全{len(tests)}件（単体 {units}件／外部 {externals}件）。", "",
        ":::{dropdown} 6.1. 一覧表", "",
        "```{needtable}", ":style: table",
        f':filter: type in ("unit_result", "external_result") and spec_rev == "{scope["spec_rev"]}" '
        f'and tool_ver == "{scope["tool_ver"]}" and run == "{scope["run"]}" and env == "{scope["env"]}"',
        ':columns: id;records as "項目";type_name as "種別";verdict as "判定";tool_ver as "テスト対象の版（Ver）"',
        "```", "", ":::", "",
    ]
    for section, (cls, (title, kind, prefix)) in enumerate(GROUPS.items(), 2):
        group = groups[cls]
        group_counts = Counter(outcomes[test][0] for test in group)
        summary = f"全{len(group)}件"
        if group:
            breakdown = "すべて合格" if group_counts["passed"] == len(group) else "／".join(
                f"{name} {group_counts[key]}件" for key, name in LABELS.items()
            )
            summary += f"（{breakdown}）"
        lines.extend([f"::::{{dropdown}} 6.{section}. {title}", "", summary + "。", ""])
        for test in group:
            method = test.id().split(".")[-1]
            cid = method.removeprefix("test_")
            verdict, detail = outcomes[test]
            result_id = f"{prefix}_{cid.removeprefix('TC_')}"
            description = test.shortDescription() or cid
            number = description.partition("　")[0]
            lines.extend([
                f":::{{dropdown}} {LABELS[verdict]}｜{number}", "",
                f"```{{{kind}}} {LABELS[verdict]} · {cid}",
                f":id: {result_id}", f":records: {cid}",
                *(f":{key}: {value}" for key, value in scope.items()),
                f":verdict: {verdict}", "", f"検証内容　{description}", "",
                f"実行記録　`{cls.__name__}.{method}` → **{verdict}**"
                + (f"（{detail}）" if detail else ""), "```", "", ":::", "",
            ])
        lines.extend(["::::", ""])
    lines.append(":::::")
    with_cover = replace_generated(template, "cover", "\n".join(cover))
    return replace_generated(with_cover, "records", "\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="記録済みの版と現在のファイルを照合する")
    args = parser.parse_args()
    scope = {
        "tool_ver": revision(["tool/" + name for name in (
            "run.bat", "main.py", "config.ini", "engine.py", "matlab_stub.py"
        )]),
        "spec_rev": revision([
            *changes.UPSTREAM, "docs/index.md",
            "docs/items.md", "docs/matrix.py", "docs/rationale.py", "docs/case_defaults.py", "docs/viewpoints.py",
            "tests/test_tool.py", "tests/gui_driver.py",
            *(path.relative_to(ROOT).as_posix() for path in sorted((DOCS / "features").glob("*.md"))),
        ]),
        "env": f"{platform.system()}-Python{platform.python_version()}-Tk-MATLAB-stub",
        "run": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ"),
    }
    recorded = json.loads((DOCS / "run_scope.json").read_text(encoding="utf-8"))
    if args.check:
        if any(scope[key] != recorded[key] for key in ("tool_ver", "spec_rev")):
            raise SystemExit("記録後にツールまたは仕様が変わったため、テストの再実行が必要である。")
        check_books(DOCS, recorded, read_cases(ITEMS), LABELS)
        print("実行記録・表紙・版別一覧とツール版・仕様版が一致")
        return 0
    tests = [test for cls in GROUPS for test in unittest.defaultTestLoader.loadTestsFromTestCase(cls)]
    ids = [test.id().split(".")[-1] for test in tests]
    if not ids or len(set(ids)) != len(ids) or not all(i.startswith("test_TC_") for i in ids):
        raise SystemExit("テスト項目 ID の欠落または重複")
    cases = read_cases(ITEMS)
    methods = {name.removeprefix("test_") for name in ids}
    if set(cases) != methods:
        raise SystemExit(f"項目とテストの ID が不一致 {sorted(set(cases) ^ methods)}")
    contents = changes.current()
    result = unittest.TextTestRunner(verbosity=2, resultclass=Recorder).run(unittest.TestSuite(tests))
    if set(result.outcomes) != set(tests):
        raise SystemExit("全テストの判定を取得できなかった")
    # 結果と採用する実行回を分離し、取り込み途中の版を合格にしない。
    verdicts = {test.id().split(".")[-1].removeprefix("test_"): LABELS[outcome[0]]
                for test, outcome in result.outcomes.items()}
    update_books(DOCS, recorded, scope, cases, verdicts,
                 lambda template: render(scope, tests, result.outcomes, template))
    (DOCS / "run_scope.json").write_text(json.dumps(scope, indent=2) + "\n", encoding="utf-8")
    changes.record_run(scope["run"], contents)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
