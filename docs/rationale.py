"""節の選定理由と、必須の組み合わせから外した候補の判断を管理する。"""

from collections import Counter
from dataclasses import dataclass
from itertools import product

from matrix import AXES, PLAN
from viewpoints import edit_candidates, edit_class


@dataclass(frozen=True)
class Omission:
    cases: tuple[tuple[str, ...], ...]
    reason: str


@dataclass(frozen=True)
class Decision:
    why: str = ""
    omitted: tuple[Omission, ...] = ()


# 値は PLAN の axes 順。理由を共有できる候補だけをまとめて列挙する。
DECISIONS = {
    "TV_PARSE": Decision(
        "同じ桁制限が両辺にかかるため、片側ずつ上限を超える。先頭ゼロのある除数で数値変換後の判定も確認する。",
    ),
    "TV_BLOCK": Decision(
        "左右が異なる値なら減算と除算の入力の入れ替わりも識別できる。",
    ),
    "TV_FAULT": Decision(
        "異常終了と誤った正常応答は終了コードだけでは区別できない。保存段階の失敗も別に確認する。",
    ),
    "TV_KEYS": Decision(
        "数字は単発と連続、演算子は記号別に確認する。削除とクリアは空・1文字・複数文字で比較し、複数文字からの連続操作で消去範囲の違いを確認する。",
        (Omission(tuple(product(("削除", "クリア"), ("空", "1文字"), ("2回",))),
                  "空と1文字では初回で空になり、2回目は空からの1回と同じである。"),),
    ),
    "TV_PICK": Decision(
        "選択を中止したときの意図しない上書きを検出するため、元の保存先を設定してから確定と取消を比較する。",
    ),
    "TV_REJECT": Decision(
        "解析単体で細かな書式を押さえ、画面では原因の異なる代表値を選ぶ。",
    ),
    "TV_MODEL": Decision(
        "演算の切り替えは右辺2にそろえて比較する。除算だけは、ゼロ除算と成功の境界を確かめるため右辺1を追加する。",
        (Omission((('加算', '1'), ('減算', '1'), ('乗算', '1')),
                  "除算以外は右辺2で種類を判別できる。"),),
    ),
    "TV_SAVE": Decision(
        "モデルとログの更新方式が異なるため、両方が既にある状態でも確認する。",
        (Omission((('なし', 'あり'),),
                  "ログの追記はモデルの有無で分岐しない。既存モデルありで全置換とログ追記の違いを確認する。"),),
    ),
    "TV_STOP": Decision(
        "終了コードが正常でも中身が不正な場合と、応答自体が返らない場合では、プロセスの回収手順が異なる。",
        (Omission((('応答停止', 'なし'),),
                  "応答期限の判定は保存先に依存しない。既存モデルありで終了とファイルの保護を同時に確認する。"),),
    ),
    "TV_PATH": Decision(
        "各項目でパスの条件を1つだけ変え、拡張子の大文字を有効な対照例にする。",
    ),
}


def omission_review(section, decision):
    """星取り表に出す値の直積を母集団とし、項目の増減に左右されずに判定する。"""
    required = set(section.required)
    candidates = set(product(*(set(values) for values in zip(*section.required))))
    # 数字・演算・編集は排他的な操作であり、編集だけが表示状態と回数の直積を持つ。
    if section.axes == ("keys",):
        required = {edit_class(keys) for keys, in section.required}
        candidates = set(edit_candidates())
    counts = Counter(case for group in decision.omitted for case in group.cases)
    explained = {case for group in decision.omitted if group.reason.strip() for case in group.cases}
    duplicates = {case for case, count in counts.items() if count > 1}
    optional = candidates - required
    issues = []
    if len(required) != len(section.required) or required - candidates:
        issues.append("観点の組み合わせが重複または範囲外")
    for label, cases in [
        ("省略理由なし", optional - explained),
        ("必須と省略が重複", required & counts.keys()),
        ("範囲外の省略", counts.keys() - candidates),
        ("省略の重複", duplicates),
    ]:
        for case in sorted(cases):
            issues.append(f"{label} ({', '.join(case)})")
    return len(candidates), len((optional & explained) - duplicates), issues


def summary():
    total = required = explained = 0
    for features in PLAN.values():
        for feature in features.values():
            for vid, section in feature.sections.items():
                count, justified, _ = omission_review(section, DECISIONS.get(vid, Decision()))
                total += count
                required += len(section.required)
                explained += justified
    return (f"組み合わせ候補 {total} 通りのうち、必須 {required} 通り、"
            f"理由付き省略 {explained} 通り、理由未記入・重複 {total - required - explained} 通り")

# 節の内容は test_view の本文を使い、目的だけを別に記す。
PURPOSES = {
    "TV_PARSE": "数値に変換する前に桁数と書式を判定できるか確かめる。",
    "TV_BLOCK": "演算の種類が変わっても左右の入力が逆転しないことを確かめる。",
    "TV_FAULT": "途中まで作った結果が既存モデルを壊さないことを確かめる。",
    "TV_KEYS": "押した順に式が表示され、修正範囲を選べることを確かめる。",
    "TV_PICK": "選択を中止しても保存先が消えないことを確かめる。",
    "TV_REJECT": "誤った式をスタブへ渡さずに修正できることを確かめる。",
    "TV_MODEL": "入力した演算が保存ファイルとプレビューの両方に反映されることを確かめる。",
    "TV_SAVE": "一度の操作で1件だけ生成し、終了後に保存と追記を完了できることを確かめる。",
    "TV_STOP": "失敗したジョブが終了し、元のモデルを保護できることを確かめる。",
    "TV_PATH": "保存できないパスを生成前に利用者に知らせることを確かめる。",
}

ROW_NOTES = {
    ("TV_PARSE", "先頭ゼロ", "除数ゼロ"): "先頭ゼロを含めて値を判定する。",
    ("TV_BLOCK", "演算", "減算"): "左右が逆なら結果の符号が変わる。",
    ("TV_FAULT", "保存", "置換不可"): "一時ファイルからの置換だけを失敗させる。",
    ("TV_PICK", "選択の終了方法", "取消"): "元のパスを保持する。",
    ("TV_KEYS", "数字入力", "同じ数字を連続"): "先頭のゼロも表示に残す。",
    ("TV_KEYS", "演算キー", "*"): "画面の × に対応。",
    ("TV_KEYS", "演算キー", "÷"): "表示記号は / 。",
    ("TV_REJECT", "除数", "ゼロ"): "構文が正しくても除算できない値。",
    ("TV_PATH", "拡張子", "大文字"): "小文字と同じ扱い。",
    ("TV_MODEL", "右辺", "1"): "除数0は式の拒否テストで扱う。",
    ("TV_SAVE", "既存モデル", "あり"): "モデルは全置換、ログは追記。",
    ("TV_STOP", "既存モデル", "あり"): "失敗前後のバイト列を比較する。",
}

SECTIONS = {vid: section for features in PLAN.values() for feature in features.values()
            for vid, section in feature.sections.items()}


def row_note(vid, axis, value):
    """省略理由を該当する行に表示し、補足と併記する。"""
    axes = SECTIONS[vid].axes
    parts = []
    for group in DECISIONS.get(vid, Decision()).omitted:
        for case in group.cases:
            if vid == "TV_KEYS":
                if len(case) != 3 or (axis, value) != (case[0] + "回数", case[2]):
                    continue
                states = "・".join(c[1] for c in group.cases if len(c) == 3
                                  and (c[0], c[2]) == (case[0], case[2]))
                prefix = f"{states}からの{value}操作を省略。"
            elif len(case) == len(axes) and (axis, value) == (AXES[axes[0]][0], case[0]):
                prefix = " × ".join(AXES[k][0] + "「" + v + "」" for k, v in zip(axes[1:], case[1:])) + "を省略。"
            else:
                continue
            parts.append(prefix + (group.reason.strip() or "省略理由未記入"))
    if note := ROW_NOTES.get((vid, axis, value)):
        parts.append(note)
    return " ".join(dict.fromkeys(parts))
