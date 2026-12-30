"""要求から実行結果までの繋がりと、観点の網羅を監査する。指摘があれば終了コード1で終わる。

python docs/audit.py _build/html/needs.json

現在のテスト仕様書 Ver（spec_rev）とテスト対象 Ver（tool_ver）を JSON で出す。
python docs/audit.py --scope
"""

from collections import Counter
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from tables import CONDITIONS, EXPECTATIONS, SETTINGS, combinations, marks, omissions, order, parse, parse_notes

ROOT = Path(__file__).resolve().parent.parent
# 種類ごとの親へのリンクと、接続できる種類。
PARENTS = {
    "spec": ("specifies", {"req"}),
    "design": ("designs", {"spec"}),
    "impl": ("implements", {"design"}),
    "unit_spec": ("targets", {"req"}),
    "external_spec": ("targets", {"req"}),
    "test_view": ("in_spec", {"unit_spec", "external_spec"}),
    "test": ("covers", {"test_view"}),
    "unit_result": ("records", {"test"}),
    "external_result": ("records", {"test"}),
}
MAIN = {"req": "specifies_back", "spec": "designs_back", "design": "implements_back", "impl": None}
WAIVER_FIELDS = {"reason": "理由", "risk": "残るリスク", "alternative": "代替確認",
                 "review_when": "見直し条件", "approval": "承認"}
LABELS = {"passed": "合格", "failed": "不合格", "error": "実行エラー", "skipped": "未実施"}


@dataclass
class Report:
    verdict: str
    checks: dict


@cache
def current_scope():
    """採用する結果の版。別の端末でも同じ値になるように、改行コードと並び順を OS によらずそろえる。"""
    scope = {}
    for key, kind in (("spec_rev", "spec"), ("tool_ver", "tool")):
        digest = sha256()
        for pattern in SETTINGS["files"][kind]:
            paths = sorted(ROOT.glob(pattern), key=lambda path: path.as_posix())
            if not paths:
                raise ValueError(f"版の対象ファイルがない {pattern}")
            for path in paths:
                digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
                digest.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
        scope[key] = digest.hexdigest()[:12]
    return scope


def of(needs, kind):
    """種類ごとの need。項目は No. の順、ほかは元の順に並べる。"""
    return sorted((need for need in needs.values() if need["type"] == kind), key=order)


def children(needs, need):
    """本流で1つ下の工程。"""
    return [needs[nid] for nid in need[MAIN[need["type"]]]]


def requirements(needs, nid):
    """上流へたどって着く要求。"""
    link, allowed = PARENTS.get(needs[nid]["type"], (None, ()))
    if link is None:
        return {nid}
    return {root for parent in needs[nid][link] if parent in needs and needs[parent]["type"] in allowed
            for root in requirements(needs, parent)}


def test_spec(needs, item):
    """項目が属する単体・外部のテスト仕様。途中のリンクが不正なら None。"""
    need = item
    for link, kinds in (("covers", {"test_view"}), PARENTS["test_view"]):
        need = needs.get(next(iter(need[link]), None))
        if not need or need["type"] not in kinds:
            return None
    return need


def direct_items(needs, nid, *, external):
    """対象を直接検証する項目。上流や下流へのリンクからは推定しない。"""
    return [item for item in of(needs, "test") if nid in item["verifies"] and (spec := test_spec(needs, item))
            and (spec["type"] == "external_spec" or not external)]


def approved(needs, nid):
    """対象そのものを承認済みで対象外にした理由。"""
    return " ".join(w["reason"] for w in of(needs, "waiver")
                    if nid in w["waives"] and (w["approval"] or "").startswith("承認済み"))


def outcome(needs, item):
    """現在の版の結果と、対象外の理由を返す。"""
    recorded = [n for kind in ("unit_result", "external_result") for n in of(needs, kind) if item["id"] in n["records"]]
    adopted = [n for n in recorded if all(n[key] == value for key, value in current_scope().items())]
    if len(adopted) > 1:
        return "結果が重複", ""
    verdict = LABELS[adopted[0]["verdict"]] if adopted else "要再実行" if recorded else "未実施"
    if verdict == "未実施" and (reason := approved(needs, item["id"])):
        return "対象外", reason
    return verdict, ""


def check_link(needs, need):
    link, allowed = PARENTS[need["type"]]
    if not need[link] or any(nid not in needs or needs[nid]["type"] not in allowed for nid in need[link]):
        return f"{link} の接続先が不正"
    if need["type"] != "test":
        return ""
    if len(need["covers"]) != 1:
        return "covers は1つの節だけを指す"
    if not need["verifies"] or any(nid not in needs or needs[nid]["type"] not in MAIN for nid in need["verifies"]):
        return "verifies の接続先が不正"
    if not (spec := test_spec(needs, need)):
        return "節がテスト仕様に属していない"
    outside = [nid for nid in need["verifies"] if not requirements(needs, nid) & set(spec["targets"])]
    return f"テスト仕様の対象要求に属さない検証対象 {'・'.join(outside)}" if outside else ""


def check_external(needs, need):
    if direct_items(needs, need["id"], external=True) or approved(needs, need["id"]):
        return ""
    return "外部テスト項目がない"


def check_design(needs, design):
    if design["design_test"] not in ("required", "optional") or not design["test_reason"]:
        return "design_test または test_reason が未記入"
    if design["design_test"] == "required" and not direct_items(needs, design["id"], external=False):
        return "直接検証する項目がない"
    return ""


def check_split(needs, spec):
    """組み合わせは節の中だけで数える。節をまたぐ観点を組み合わせない理由は、機能ごとにまとめて書く。"""
    return "" if len(spec["in_spec_back"]) < 2 or spec["content"].strip() else "節を分けた理由が未記入"


def pairs(values):
    """「観点=値」の集合。"""
    return {f"{axis}={value}" for axis, choices in values.items() for value in choices}


def groups(values, points):
    """「値×値」の集合。"""
    return {"×".join(group) for group in combinations(values, points)}


def check_view(needs, view):
    points = parse(view["points"])
    if not (points and view["purpose"] and view["reason"] and view["content"].strip()):
        return "観点・テスト目的・テスト内容・選定理由のいずれかが未記入"
    if view["combine"] not in (None, "", "each"):
        return "combine は each だけを指定できる"
    items = [item for item in of(needs, "test") if view["id"] in item["covers"]]
    found = [marks(item, points) for item in items]
    omitted = [parse(waiver["omits"]) for waiver in omissions(needs, view["id"])]
    planned = pairs(points)
    checked = set().union(*map(pairs, found))
    whole = [values for values in found if points.keys() <= values.keys()]
    counts = Counter(group for values in whole for group in groups(values, points))
    issues = [
        ("計画にない値", checked - planned),
        ("計画にない値の補足", {f"{axis}={value}" for axis, value, _ in parse_notes(view["notes"])} - planned),
        ("計画にない値の省略", set().union(*map(pairs, omitted)) - planned),
        ("同じ組み合わせの項目が複数", {group for group, count in counts.items() if count > 1}),
    ]
    if view["combine"] == "each":
        # 観点を1つだけ挙げた省略は、その値を確認しないことを表す。
        skipped = set().union(*(pairs(values) for values in omitted if len(values) == 1))
        needed, covered, unit = planned, checked, "値"
    else:
        skipped = set().union(*(groups(values, points) for values in omitted))
        needed, covered, unit = groups({}, points), counts.keys(), "組み合わせ"
        issues.append(("観点の値が足りない項目",
                       {item["case_no"] for item, values in zip(items, found) if values not in whole}))
    issues += [(f"項目も省略の記録もない{unit}", needed - covered - skipped),
               (f"項目があるのに省略した{unit}", covered & skipped)]
    return "。".join(f"{label} {'、'.join(sorted(names))}" for label, names in issues if names)


def check_item(needs, item):
    spec = test_spec(needs, item)
    prefix = "U" if spec and spec["type"] == "unit_spec" else "E"
    number = item["case_no"] or ""
    if not re.fullmatch(prefix + r"\d+-\d{2,}", number):
        return f"case_no は {prefix}1-01 の形にする"
    if sum(other["case_no"] == number for other in of(needs, "test")) > 1:
        return "case_no が重複"
    peers = [other for other in of(needs, "test") if other["covers"] == item["covers"]]
    for fields in (CONDITIONS, EXPECTATIONS):
        used = [key for key in fields if any(other[key] for other in peers)]
        if missing := [fields[key]["label"] for key in used if not item[key] or item[key] in ("—", "同上")]:
            return f"省略せずに書く {'・'.join(missing)}"
    for key, field in CONDITIONS.items():
        if "samples" in field and item[key] and item[key] not in field["samples"]:
            return f"共通設定に定義のない試料 {item[key]}"
    return "" if any(item[key] for key in EXPECTATIONS) else "期待値がない"


def check_waiver(needs, waiver):
    missing = [label for key, label in WAIVER_FIELDS.items() if not waiver[key]]
    if missing:
        return f"未記入 {'・'.join(missing)}"
    if not waiver["waives"] or any(nid not in needs for nid in waiver["waives"]):
        return "waives の接続先が不正"
    if any(needs[nid]["type"] == "test_view" for nid in waiver["waives"]) and not waiver["omits"]:
        return "省略する組み合わせ omits が未記入"
    numbers = {item["case_no"] for item in of(needs, "test")}
    lost = [number for number in re.findall(r"[UE]\d+-\d+", waiver["alternative"]) if number not in numbers]
    return f"代替確認の項目がない {'・'.join(lost)}" if lost else ""


def check_result(needs, item):
    label, _ = outcome(needs, item)
    return "" if label in ("合格", "対象外") else label


def audit(needs):
    """確認ごとに、対象の数と指摘を集める。"""
    checks = {}
    for name, kinds, judge in (
        ("リンクの接続先", PARENTS, check_link),
        ("要求・仕様・設計の次の工程", ("req", "spec", "design"),
         lambda needs, need: "" if children(needs, need) else "次の工程がない"),
        ("要求の外部テスト", ("req",), check_external),
        ("仕様の外部テスト", ("spec",), check_external),
        ("設計の直接テスト", ("design",), check_design),
        ("節を分けた理由", ("unit_spec", "external_spec"), check_split),
        ("節ごとの観点の値と組み合わせ", ("test_view",), check_view),
        ("項目の記載", ("test",), check_item),
        ("省略・対象外の記録", ("waiver",), check_waiver),
        ("実行結果", ("test",), check_result),
    ):
        targets = [need for kind in kinds for need in of(needs, kind)]
        checks[name] = len(targets), {n["id"]: message for n in targets if (message := judge(needs, n))}
    waiting = [w for w in of(needs, "waiver") if not (w["approval"] or "").startswith("承認済み")]
    failed = any(problems for _, problems in checks.values())
    return Report("不可" if failed else "条件付き可（省略・対象外の承認待ち）" if waiting else "可", checks)


def matrix(needs):
    """仕様ごとの行に、要求・設計・実装・外部テスト項目を対応させる。

    要求を直接検証する項目だけの行は、仕様のない要求にだけ出す。表示の規則で、監査の数え方とは関係しない。
    """
    for requirement in of(needs, "req"):
        specs = children(needs, requirement)
        if not specs:
            yield requirement, None, [], [], direct_items(needs, requirement["id"], external=True)
        for spec in specs:
            designs = children(needs, spec)
            built = {n["id"]: n for design in designs for n in children(needs, design)}
            yield requirement, spec, designs, list(built.values()), direct_items(needs, spec["id"], external=True)


def main():
    if sys.argv[1] == "--scope":
        print(json.dumps(current_scope()))
        return False
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    needs = data["versions"][data["current_version"]]["needs"]
    report = audit(needs)
    print(f"判定 {report.verdict}")
    for name, (total, problems) in report.checks.items():
        print(f"{name} {total - len(problems)}/{total}")
        for nid, message in problems.items():
            print(f"  {needs[nid]['case_no'] or nid} {message}")
    return any(problems for _, problems in report.checks.values())


if __name__ == "__main__":
    sys.exit(main())
