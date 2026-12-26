"""観点カタログ、適用表、HTML と CLI で共用する網羅性監査。"""

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from matrix import AXES, EXPECTATIONS, EXPECTATION_FIELDS, PLAN, condition_text
from rationale import DECISIONS, Decision, omission_review, summary

# テスト観点の viewpoint は、このカタログのキーから選ぶ。
VIEWS = {
    "domain": "有効・無効の入力区分による応答差",
    "boundary": "判定が切り替わるしきい値とその前後",
    "state": "履歴や操作順による状態遷移と復帰",
    "interaction": "複数条件や設定の組合せ",
    "fault_response": "異常検出時の保護・安全中断・縮退",
    "timing": "処理時間・期限・タイムアウトの挙動",
    "security_behavior": "許可・拒否や外部入力の安全な扱い",
}
METHODS = [
    "equivalence_partition",
    "boundary_value",
    "state_transition",
    "decision_table",
    "error_guessing",
]

# テスト実行時に選んだ版・環境・実行回に一致する結果だけを採用する。
SCOPE = json.loads(Path(__file__).with_name("run_scope.json").read_text(encoding="utf-8"))
if set(SCOPE) != {"tool_ver", "spec_rev", "env", "run"} or not all(SCOPE.values()):
    raise ValueError("採用する実行条件が不完全です")

IMPLEMENTATIONS = {
    "DS_CSV": {"IMP_BATCH", "IMP_INI", "IMP_MATLAB"},
    "DS_SAVE": {"IMP_PY"},
}


def differences(planned, actual):
    counts = Counter(actual)
    groups = (
        ("不足", planned - counts.keys()),
        ("余分", counts.keys() - planned),
        ("重複", {key for key, count in counts.items() if count > 1}),
    )
    return " / ".join(
        f"{label} {', '.join(sorted(values))}" for label, values in groups if values
    )


# 子から親へのリンクをたどり、正しい型の親にだけ子を集計する。
MAIN_TYPES = ("req", "spec", "design", "impl")
LEVELS = {"unit_spec": "unit_result", "external_spec": "external_result"}
PARENTS = {
    "spec": ("specifies", ("req",)),
    "design": ("designs", ("spec",)),
    "impl": ("implements", ("design",)),
    "test_view": ("in_spec", tuple(LEVELS)),
    "test": ("checks", tuple(LEVELS)),
    **{kind: ("targets", ("req",)) for kind in LEVELS},
    **{kind: ("records", ("test",)) for kind in LEVELS.values()},
}
NEXT = dict(zip(MAIN_TYPES, MAIN_TYPES[1:]))


def root_of(nid, parent):
    """型検査済みの親リンクだけをたどる。"""
    while nid in parent:
        nid = parent[nid]
    return nid


def check_direct_coverage(rows, parent, findings):
    """直接リンクの網羅と実行結果を分ける。親や下流へのリンクからは推定しない。"""
    external = set()
    tested_designs = set()
    for iid, item in rows.items():
        if item["type"] != "test" or iid not in parent:
            continue
        sid = parent[iid]
        rid = parent.get(sid)
        targets = item["verifies"]
        if not targets or any(
            tid not in rows or rows[tid]["type"] not in MAIN_TYPES
            or root_of(tid, parent) != rid for tid in targets
        ):
            findings["target"][iid] = f"検証対象が要求の本流にない {targets}"
            continue
        # 親の型を検査済みでも、同じ仕様の「項目」と「観点」は区別する。
        views = item["covers"]
        if (len(views) != 1 or parent.get(views[0]) != sid
                or rows[views[0]]["type"] != "test_view"):
            continue
        if rows[sid]["type"] == "external_spec":
            external.update(targets)
        tested_designs.update(tid for tid in targets if rows[tid]["type"] == "design")

    for nid, node in rows.items():
        kind = node["type"]
        if kind == "spec" and nid not in external:
            findings["spec_gap"][nid] = "外部テスト項目がない仕様"
        elif kind == "req" and nid not in external:
            findings["req_gap"][nid] = "外部テスト項目がない要求"
        elif kind == "design":
            decision = node.get("design_test")
            if decision not in ("required", "optional") or not (node.get("test_reason") or "").strip():
                findings["decision"][nid] = "設計テストの要否または根拠が不正"
            elif decision == "required" and nid not in tested_designs:
                findings["design_gap"][nid] = "テストが必要な設計に項目がない"


def combination(values):
    return "(" + ", ".join(values) + ")"


def check_spec(spec, feature, children, findings, portable, accepted):
    sid = spec["id"]
    views = {n["id"]: n for n in children[sid] if n["type"] == "test_view"}
    items = [n for n in children[sid] if n["type"] == "test"]
    plan = feature.sections
    gap = differences(set(plan), views.keys())
    if gap:
        findings["views"][sid] = f"必須観点の差分 {gap}"

    # 同じテスト仕様の観点に一意に属する項目だけを充足数に含める。
    numbers = Counter(item["case_no"] for item in items)
    assigned = defaultdict(list)
    for item in items:
        iid = item["id"]
        number = item["case_no"]
        if not re.fullmatch(re.escape(feature.prefix) + r"-[0-9]{2,}", number) or numbers[number] != 1:
            findings["number"][iid] = f"項目No.が不正 {number}"
        required = EXPECTATIONS[sid]
        present = {key for key in EXPECTATION_FIELDS if (item.get(key) or "").strip()}
        issue = differences(set(required), present)
        # バッチの設定変更と異常からの復帰は、各観測点に2回分の値を持つ。
        runs = 2 if item["covers"] == ["TV_BATCH"] or item["previous_run"] == "必須列エラー" else 1
        for key in required:
            if key in present:
                values = item[key].split(" → ")
                if len(values) != runs or any(not v.strip() or "→" in v for v in values):
                    issue += f" {key} は{runs}回分必要"
        if issue:
            findings["expectations"][iid] = f"{number} 期待値の不備 {issue.strip()}"
        covers = item["covers"]
        if not covers:
            findings["orphan"][iid] = "テスト観点に未所属"
        elif len(covers) != 1 or covers[0] not in views:
            findings["orphan"][iid] = f"所属観点が不正 {covers}"
        elif covers[0] in plan:
            axes = plan[covers[0]].axes
            values = tuple(item[key] for key in axes)
            invalid = [key for key in axes if item[key] not in AXES[key][1]]
            extra = [key for key in AXES if key not in axes and item[key]]
            if invalid or extra:
                findings["values"][iid] = f"観点値が不正 {invalid + extra}"
            else:
                assigned[covers[0]].append(combination(values))
                if item["stimulus"] != condition_text(item, axes):
                    findings["condition"][iid] = f"{number} 観点値と入力条件が不一致"

        result = check_results(iid, LEVELS[spec["type"]], children[iid], findings, portable)
        if result is not None:
            accepted[iid] = result
        if iid in findings["unknown"] or iid in findings["failed"]:
            findings["pending"][sid] = "未合格の項目あり"

    if not items:
        findings["pending"][sid] = "テスト項目なし"
    for vid in sorted(views.keys() & plan.keys()):
        _, _, issues = omission_review(plan[vid], DECISIONS.get(vid, Decision()))
        if issues:
            findings["omissions"][vid] = " / ".join(issues)
        if not assigned[vid]:
            findings["empty"][vid] = "テスト項目なし"
        gap = differences({combination(v) for v in plan[vid].required}, assigned[vid])
        if gap:
            findings["items"][vid] = f"組み合わせ {gap}"


def audit(needs, *, portable=False):
    rows, findings, _ = audit_report(needs, portable=portable)
    return rows, findings


def audit_report(needs, *, portable=False):
    """詳細表と同じ指摘に加え、対象の実行条件に一意に一致した記録を返す。"""
    accepted = {}
    rows = {n["id"]: n for n in needs if n.get("is_need", True)}
    reqs = {key for key, n in rows.items() if n["type"] == "req"}
    if PLAN.keys() - reqs:
        raise ValueError(f"適用表にある要求が未定義 {sorted(PLAN.keys() - reqs)}")

    findings = defaultdict(dict)
    children = defaultdict(list)
    parent = {}
    for nid, node in rows.items():
        kind = node["type"]
        if kind not in PARENTS:
            continue
        link, allowed = PARENTS[kind]
        ids = node[link]
        if len(ids) != 1 or ids[0] not in rows or rows[ids[0]]["type"] not in allowed:
            findings["links"][nid] = f"{link} の親が不正 {ids}"
            continue
        parent[nid] = ids[0]
        children[ids[0]].append(node)

    check_direct_coverage(rows, parent, findings)

    # 親があっても、次の工程へつながらない枝が一つでもあれば検出する。
    for nid, node in rows.items():
        expected = NEXT.get(node["type"])
        if expected and not any(c["type"] == expected for c in children[nid]):
            findings["chain"][nid] = f"本流の接続先なし {expected}"

    for did, expected in IMPLEMENTATIONS.items():
        if did not in rows:
            raise ValueError(f"実装の割当先となる設計が未定義 {did}")
        gap = differences(expected, (n["id"] for n in children[did] if n["type"] == "impl"))
        if gap:
            findings["chain"][did] = f"実装の差分 {gap}"

    for rid in sorted(reqs):
        specs = [s for s in children[rid] if s["type"] in LEVELS]
        if not specs:
            findings["untested"][rid] = "テスト仕様なし"
        if rid not in PLAN:
            findings["levels"][rid] = "適用表にない要求"
            continue
        plan = PLAN[rid]
        if {feature.kind for feature in plan.values()} != LEVELS.keys():
            raise ValueError(f"適用表のテスト種別が不正 {rid}")
        gap = differences(set(plan), (spec["id"] for spec in specs))
        if gap:
            findings["levels"][rid] = f"機能別テスト仕様の差分 {gap}"
        for spec in specs:
            sid = spec["id"]
            if sid not in plan:
                continue
            if plan[sid].kind != spec["type"]:
                findings["links"][sid] = f"テスト仕様の種別が不正 {spec['type']}"
            check_spec(spec, plan[sid], children, findings, portable, accepted)

    # どの枝の不備も、親をたどって該当する要求の未完一覧に反映する。
    for nid in sorted(set().union(*findings.values())):
        rid = root_of(nid, parent)
        if rid in reqs:
            findings["open"][rid] = "未完"
    return rows, findings, accepted


def platform_skip(cid, env):
    """監査を実行中のホストではなく、テストの記録環境で判定する。"""
    if cid == "TC_BATCH":
        return not env.startswith("Windows-")
    if cid == "TC_MATLAB":
        return "-no-matlab" in env
    if cid in {"TC_INPUT_DENIED", "TC_OUTPUT_DENIED", "TC_OUTPUT_PARENT_DENIED"}:
        return env.endswith("-no-posix-dac")
    return False


def check_results(cid, expected_type, results, findings, portable):
    matches = []
    for result in results:
        if result["type"] != expected_type:
            findings["links"][result["id"]] = f"{cid} の結果種別が不正（期待 {expected_type}）"
        elif all(result[key] == value for key, value in SCOPE.items()):
            matches.append(result)

    if not matches:
        findings["unknown"][cid] = "対象の結果なし" if results else "結果なし"
    elif len(matches) > 1:
        findings["unknown"][cid] = "対象の結果が重複"
    elif matches[0]["verdict"] != "passed":
        verdict = matches[0]["verdict"]
        # Python 経路の監査でも結果の欠落・重複や実際の失敗は除外しない。
        if portable and verdict == "skipped" and platform_skip(cid, SCOPE["env"]):
            return matches[0]
        mode = "failed" if verdict in ("failed", "error") else "unknown"
        findings[mode][cid] = f"{matches[0]['id']} 実行結果 {verdict}"
    return matches[0] if len(matches) == 1 else None


def find(needs, results, **kwargs):
    """Sphinx-Needs の needtable フィルタ。"""
    rows, findings = audit(needs)
    results.extend(rows[nid] for nid in sorted(findings[kwargs["arg1"]]))


def coverage_counts(rows, findings):
    """直接リンクが必要な対象と、網羅済みの数を CLI・HTML で共有する。"""
    for kind, group, label in [
        ("spec", "spec_gap", "仕様（外部）"),
        ("req", "req_gap", "要求（外部）"),
        ("design", "design_gap", "要テスト設計（単体・外部）"),
    ]:
        total = sum(
            1 for n in rows.values() if n["type"] == kind
            and (kind != "design" or (
                n.get("design_test") == "required" and n["id"] not in findings["decision"]
            ))
        )
        yield group, label, total - len(findings[group]), total


def main():
    parser = argparse.ArgumentParser(description="本流・テスト仕様・テスト結果を監査します")
    parser.add_argument("needs_json", type=Path, help="今回のビルドが出力した needs.json")
    parser.add_argument("--portable", action="store_true",
                        help="記録環境で実施できないバッチ・MATLAB・権限テストの明示的なスキップを除外")
    args = parser.parse_args()
    try:
        data = json.loads(args.needs_json.read_text(encoding="utf-8"))
        needs = data["versions"][data["current_version"]]["needs"]
        rows, findings = audit(needs.values(), portable=args.portable)
    except (OSError, KeyError, ValueError) as error:
        print(f"監査エラー {error}")
        return 1

    for group, label, covered, total in coverage_counts(rows, findings):
        print(f"直接リンク網羅 {label} {covered}/{total}")
    print(summary())
    problems = [f"{nid} {msg}" for group in findings.values() for nid, msg in group.items()]
    if problems:
        print("\n".join(problems))
        return 1
    print("本流・テスト仕様・テスト結果の監査 OK")
    if args.portable:
        excluded = sorted(n["records"][0] for n in rows.values()
                          if n["type"] in LEVELS.values() and n["verdict"] == "skipped"
                          and all(n[key] == value for key, value in SCOPE.items()))
        if excluded:
            print("環境による未実施（合格には含めません）", ", ".join(excluded))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
