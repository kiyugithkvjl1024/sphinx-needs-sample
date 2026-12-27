"""監査結果を、判定・状態・優先度・工程の段ごとに数える。HTML と CLI で共用する。"""

from collections import Counter, defaultdict
from dataclasses import dataclass

from changes import DERIVED
from matrix import PLAN
from rationale import DECISIONS, Decision, omission_review

PRIORITIES = {"high": "高", "medium": "中", "low": "低"}
UNAPPROVED = "未承認"
# テスト仕様は「確認することを決めたか」、テスト結果は「実行してどうだったか」を表す。
# 母集団も状態も異なるため、別々に数える。
SPEC_STATES = {"covered": "項目あり", "gap": "抜け", "waived": "省略（理由あり）"}
RESULT_STATES = {"passed": "合格", "stale": "要再確認", "unknown": "未実施・結果なし", "failed": "失敗"}
# 失敗・未実施・合格後の変更以外は、すべてリンクまたは定義の不足として扱う。
RUN = {"failed", "unknown"}


@dataclass(frozen=True)
class Stage:
    parent: str
    child: str
    done: int
    total: int
    required: bool = True


def item_state(item, findings, accepted):
    if item["id"] not in accepted:
        return "unknown"
    for state in ("failed", "unknown", "stale"):
        if item["id"] in findings[state]:
            return state
    return "passed"


def external_items(rows, findings):
    """監査と同じく、同じ外部テスト仕様内の観点に所属する直接リンクだけを採用する。"""
    verified = defaultdict(list)
    for item in sorted(rows.values(), key=lambda node: (node.get("case_no") or "", node["id"])):
        if item["type"] != "test" or any(item["id"] in findings[k] for k in ("links", "target")):
            continue
        if len(item["checks"]) != 1 or len(item["covers"]) != 1:
            continue
        sid, = item["checks"]
        view = rows.get(item["covers"][0])
        if (rows[sid]["type"] != "external_spec" or not view or view["type"] != "test_view"
                or view["in_spec"] != [sid]):
            continue
        for target in item["verifies"]:
            verified[target].append(item)
    return verified


def specification_counts(rows):
    """テスト仕様の網羅。星取り表の組み合わせ候補を数え、実行結果は参照しない。"""
    counts = Counter()
    for features in PLAN.values():
        for sid, feature in features.items():
            for vid, section in feature.sections.items():
                assigned = {
                    tuple(item[key] for key in section.axes) for item in rows.values()
                    if item["type"] == "test" and item["checks"] == [sid] and item["covers"] == [vid]
                }
                covered = len(assigned & set(section.required))
                total, explained, _ = omission_review(vid, section, DECISIONS.get(vid, Decision()))
                counts.update(covered=covered, waived=explained, gap=total - covered - explained)
    return counts


def result_counts(rows, findings, accepted):
    """テスト結果の状態。定義済みのテスト項目を母集団とし、項目の抜けは含めない。"""
    return Counter(item_state(n, findings, accepted) for n in rows.values() if n["type"] == "test")


def priorities(rows):
    """仕様の優先度を、リンクでつながる項目へ引き継ぐ。複数あれば最も高いものを使う。"""
    order = list(PRIORITIES)
    found = {nid: node["priority"] for nid, node in rows.items() if node["type"] == "spec"}

    def inherit(pairs):
        for nid, source in pairs:
            if source in found and (nid not in found or order.index(found[source]) < order.index(found[nid])):
                found[nid] = found[source]

    def links(kind, option):
        return [(node, pid) for node in rows.values() if node["type"] == kind for pid in node[option]]

    inherit((pid, node["id"]) for node, pid in links("spec", "specifies"))
    inherit((node["id"], pid) for node, pid in links("design", "designs"))
    inherit((node["id"], pid) for node, pid in links("impl", "implements"))
    inherit((node["id"], pid) for node, pid in links("test", "verifies"))
    for kind in ("unit_spec", "external_spec"):
        inherit((node["id"], pid) for node, pid in links(kind, "targets"))
    inherit((pid, node["id"]) for node, pid in links("test", "covers"))
    inherit((node["id"], pid) for node, pid in links("test_view", "in_spec") if node["id"] not in found)
    return found


def spec_states(rows, findings, accepted):
    """仕様ごとに、テスト仕様の有無（linked）とテスト結果（executed・passed）を区別する。"""
    verified = external_items(rows, findings)
    states = {}
    for sid in (n["id"] for n in rows.values() if n["type"] == "spec"):
        items = verified[sid]
        states[sid] = {
            "linked": bool(items),
            "executed": bool(items) and all(
                i["id"] in accepted and accepted[i["id"]]["verdict"] != "skipped" for i in items),
            "passed": bool(items) and all(item_state(i, findings, accepted) == "passed" for i in items),
        }
    return states


def priority_counts(rows, findings, accepted):
    states = spec_states(rows, findings, accepted)
    for key, label in PRIORITIES.items():
        group = [state for sid, state in states.items() if rows[sid]["priority"] == key]
        yield key, label, len(group), {k: sum(s[k] for s in group) for k in ("linked", "executed", "passed")}


def stages(rows, findings, accepted):
    """規則で必要とした関係だけを網羅に数え、任意の関係は区別して返す。"""
    kinds = defaultdict(list)
    for nid, node in rows.items():
        kinds[node["type"]].append(nid)

    def without(kind, *groups):
        return sum(not any(nid in findings[g] for g in groups) for nid in kinds[kind])

    for parent, child, kind in (("要求", "仕様", "req"), ("仕様", "設計", "spec"), ("設計", "実装", "design")):
        yield Stage(parent, child, without(kind, "chain", "links"), len(kinds[kind]))
    yield Stage("要求", "外部テスト項目", without("req", "req_gap"), len(kinds["req"]))
    yield Stage("仕様", "外部テスト項目", without("spec", "spec_gap"), len(kinds["spec"]))
    designs = [rows[nid] for nid in kinds["design"]]
    needed = [d["id"] for d in designs if d.get("design_test") == "required"]
    yield Stage("設計（要テスト）", "テスト項目", sum(d not in findings["design_gap"] for d in needed), len(needed))
    direct = {target for n in rows.values() if n["type"] == "test" for target in n["verifies"]}
    optional = [d["id"] for d in designs if d.get("design_test") == "optional"]
    yield Stage("設計（任意）", "テスト項目", sum(d in direct for d in optional), len(optional), required=False)
    items = [rows[nid] for nid in kinds["test"]]
    yield Stage("テスト項目", "合格した結果", sum(item_state(i, findings, accepted) == "passed" for i in items), len(items))


def problems(findings):
    """重複を除いた指摘を、処置の異なる3種類に分ける。"""
    groups = {"gap": [], "run": [], "stale": []}
    for category, found in findings.items():
        if category not in DERIVED:
            kind = "run" if category in RUN else "stale" if category == "stale" else "gap"
            groups[kind] += [(category, nid, detail) for nid, detail in found.items()]
    return groups


def pending_waivers(rows):
    return [n["id"] for n in rows.values() if n["type"] == "waiver" and n["approval"] == UNAPPROVED]


def verdict(rows, findings):
    """抜け・失敗・要再確認は不可、理由つき省略の未承認だけが残る場合は条件付き可とする。"""
    if any(findings.values()):
        return "不可"
    return "条件付き可" if pending_waivers(rows) else "可"
