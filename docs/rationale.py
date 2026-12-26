"""節の選定理由と、必須の組み合わせから外した候補の判断を管理する。"""

from collections import Counter
from dataclasses import dataclass
from itertools import product

from matrix import AXES, PLAN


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
        "同じ桁制限が両辺にかかるため、片側ずつ上限を超えます。先頭ゼロのある除数で数値変換後の判定も確認します。",
    ),
    "TV_BLOCK": Decision(
        "左右が異なる値なら減算と除算の入力の入れ替わりも識別できます。",
    ),
    "TV_FAULT": Decision(
        "異常終了と誤った正常応答は終了コードだけでは区別できません。保存段階の失敗も別に確認します。",
    ),
    "TV_KEYS": Decision(
        "式の途中まで戻す操作と、初期状態へ戻す操作を同じ入力から比較します。",
    ),
    "TV_PICK": Decision(
        "OS 固有のダイアログ操作は戻り値だけを置き換え、GUI のボタンと出力先欄を使います。",
    ),
    "TV_REJECT": Decision(
        "解析単体で細かな書式を押さえ、画面では原因の異なる代表値を選びます。",
    ),
    "TV_MODEL": Decision(
        "演算の切り替えは右辺2にそろえて比較します。除算だけは、ゼロ除算と成功の境界を確かめるため右辺1を追加します。",
        (Omission((('加算', '1'), ('減算', '1'), ('乗算', '1')),
                  "右辺1は除算の最小の正の除数として確認します。他の演算では右辺2でブロックの種類を判別できます。"),),
    ),
    "TV_SAVE": Decision(
        "モデルとログの更新方式が異なるため、両方が既にある状態でも確認します。",
        (Omission((('なし', 'あり'),),
                  "ログの追記はモデルの有無で分岐しません。既存モデルありで全置換とログ追記の違いを確認します。"),),
    ),
    "TV_STOP": Decision(
        "終了コードが正常でも中身が不正な場合と、応答自体が返らない場合では、プロセスの回収手順が異なります。",
        (Omission((('応答停止', 'なし'),),
                  "応答期限の判定は保存先に依存しません。既存モデルありで終了とファイルの保護を同時に確認します。"),),
    ),
    "TV_PATH": Decision(
        "各項目でパスの条件を1つだけ変え、拡張子の大文字を有効な対照例にします。",
    ),
}


def omission_review(section, decision):
    """星取り表に出す値の直積を母集団とし、項目の増減に左右されずに判定する。"""
    required = set(section.required)
    candidates = set(product(*(set(values) for values in zip(*section.required))))
    counts = Counter(case for group in decision.omitted for case in group.cases)
    explained = {case for group in decision.omitted if group.reason.strip() for case in group.cases}
    duplicates = {case for case, count in counts.items() if count > 1}
    optional = candidates - required
    issues = []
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
    "TV_PARSE": "数値に変換する前に桁数と書式を判定できるか確かめます。",
    "TV_BLOCK": "演算の種類が変わっても左右の入力が逆転しないことを確かめます。",
    "TV_FAULT": "途中まで作った結果が既存モデルを壊さないことを確かめます。",
    "TV_KEYS": "押した順に式が表示され、修正範囲を選べることを確かめます。",
    "TV_PICK": "選択を中止しても保存先が消えないことを確かめます。",
    "TV_REJECT": "誤った式をスタブへ渡さずに修正できることを確かめます。",
    "TV_MODEL": "入力した演算が保存ファイルとプレビューの両方に反映されることを確かめます。",
    "TV_SAVE": "一度の操作で1件だけ生成し、終了後に保存と追記を完了できることを確かめます。",
    "TV_STOP": "失敗した生成ジョブと元のモデルがどちらも放置されないことを確かめます。",
    "TV_PATH": "保存できないパスを生成前に利用者に知らせることを確かめます。",
}

ROW_NOTES = {
    ("TV_PARSE", "formula", "8/00"): "文字数ではなく数値に変換してゼロを判定します。",
    ("TV_BLOCK", "operator_name", "減算"): "左辺が第1端子です。逆順なら符号が変わります。",
    ("TV_FAULT", "fault", "置換拒否"): "一時ファイルからの置換だけを失敗させます。",
    ("TV_PICK", "selection", "キャンセル"): "ダイアログが空文字を返す場合です。",
    ("TV_KEYS", "keys", "8+2 後に削除"): "式を確定する前の編集です。",
    ("TV_REJECT", "formula", "8/0"): "スタブの起動前に通知します。",
    ("TV_PATH", "path_kind", "拡張子.JSON"): "大文字でも生成できます。",
    ("TV_MODEL", "right_value", "1"): "除数0は入力画面の拒否テストで扱います。",
    ("TV_SAVE", "prior", "あり"): "モデルは全置換し、ログは追記します。",
    ("TV_STOP", "prior", "あり"): "失敗前後のバイト列を比較します。",
}

SECTIONS = {vid: section for features in PLAN.values() for feature in features.values()
            for vid, section in feature.sections.items()}


def omitted_label(axes, cases):
    return "、".join(" × ".join(AXES[key][0] + "「" + value + "」"
                                 for key, value in zip(axes, case)) for case in cases)


def row_note(vid, axis, value):
    """省略の組み合わせは最初の観点の該当行で説明し、他の行にも注意点を追加できる。"""
    axes = SECTIONS[vid].axes
    parts = []
    if axis == axes[0]:
        for group in DECISIONS.get(vid, Decision()).omitted:
            cases = [case for case in group.cases if case and case[0] == value]
            if cases:
                reason = group.reason.strip() or "省略理由が未記入です。"
                parts.append(f"省略　{omitted_label(axes, cases)}。{reason}")
    note = ROW_NOTES.get((vid, axis, value))
    if note:
        parts.append(note)
    return " ".join(parts)
