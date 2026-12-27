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
        "桁制限は左右それぞれにかかるため、片側ずつ5桁で超過を確認する。先頭ゼロ付き除数により数値変換後のゼロ判定も検証する。",
    ),
    "TV_BLOCK": Decision(
        "左右に異なる値（8と2）を与え、減算・除算での入力端子逆転を検出できるようにする。",
    ),
    "TV_FAULT": Decision(
        "異常終了と正常終了時の不正な応答は終了コードだけでは区別できない。保存段階・ログ段階・事前検証の障害も個別に確認する。",
    ),
    "TV_KEYS": Decision(
        "数字は単発・異種連続・同種連続、演算子は4記号を個別に確認する。削除とクリアは操作前の表示値（空・1文字・複数文字）と連続操作で切り分ける。",
        (Omission(tuple(product(("削除", "クリア"), ("空", "1文字"), ("2回",))),
                  "空と1文字では初回で空になり、2回目は空からの1回と同じ状態に帰着する。"),),
    ),
    "TV_PICK": Decision(
        "キャンセル時の意図しない上書きを検出するため、元の保存先を設定した状態で確定と取消を比較する。",
    ),
    "TV_REJECT": Decision(
        "細かな書式境界は単体テスト（U1）に委ね、画面では拒否理由の異なる代表例3件を確認する。",
    ),
    "TV_MODEL": Decision(
        "4演算の比較は右辺2にそろえる。除算のみゼロ除算との成功境界として右辺1を追加する。",
        (Omission((("加算", "1"), ("減算", "1"), ("乗算", "1")),
                  "除算以外は右辺2でブロック種別を判別できる。"),),
    ),
    "TV_SAVE": Decision(
        "モデルの全置換とログの追記は更新方式が異なるため、既存ファイルの有無を組み合わせて確認する。",
        (Omission((("なし", "あり"),),
                  "ログ追記は既存モデルの有無で分岐しない。既存モデルありの項目で全置換と追記の違いを確認する。"),),
    ),
    "TV_STOP": Decision(
        "応答内容の不正と応答停止ではプロセスの終了手順が異なるため、双方の異常を確認する。",
        (Omission((("応答停止", "なし"),),
                  "応答期限の判定と強制終了は既存モデルの有無に依存しない。既存モデルありでプロセスの終了と既存モデルの保護を同時に確認する。"),),
    ),
    "TV_PATH": Decision(
        "拒否条件を項目ごとに1つずつ変え、大文字拡張子（.JSON）を有効な対照例とする。",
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
    return (
        f"組み合わせ候補 {total} 通りのうち、必須 {required} 通り、"
        f"理由付き省略 {explained} 通り、未記入・重複 {total - required - explained} 通り"
    )


# 節の内容は test_view の本文を使い、目的だけを別に記す。
PURPOSES = {
    "TV_PARSE": "数値変換前の桁数・書式判定と変換後のゼロ除算判定を確認する。",
    "TV_BLOCK": "演算子に応じたブロック種別と左右の端子接続順を確認する。",
    "TV_FAULT": "各段階の障害時に適切な例外を返し、既存モデルを保持することを確認する。",
    "TV_KEYS": "キー操作に応じた式表示の追記・1字削除・全消去を確認する。",
    "TV_PICK": "参照の確定による出力先更新と、キャンセルによる元パス維持を確認する。",
    "TV_REJECT": "不正な式での生成指示に対し、入力式を保持したまま理由別エラーを通知することを確認する。",
    "TV_MODEL": "四則演算と除数境界に応じた保存 JSON と画面プレビューの一致を確認する。",
    "TV_SAVE": "生成中の重複起動防止、プロセスの終了確認、モデルの保存・置換、ログの新規・追記を確認する。",
    "TV_STOP": "スタブ異常応答・タイムアウト時のエラー通知、プロセス回収、既存モデル保護を確認する。",
    "TV_PATH": "出力先パスの形式・拡張子・親フォルダ有無に応じた受付と拒否を確認する。",
}

ROW_NOTES = {
    ("TV_PARSE", "先頭ゼロ", "除数ゼロ"): "文字数ではなく十進整数変換後に0を判定する。",
    ("TV_BLOCK", "演算", "減算"): "左辺を第1端子へ接続する。逆順では符号が反転する。",
    ("TV_FAULT", "保存", "置換不可"): "一時ファイルからの置換のみを失敗させる。",
    ("TV_PICK", "選択の終了方法", "取消"): "ダイアログが空文字を返すケース。",
    ("TV_KEYS", "数字入力", "同じ数字を連続"): "先頭のゼロも表示に残す。",
    ("TV_KEYS", "演算キー", "*"): "画面上の × キーに対応。",
    ("TV_KEYS", "演算キー", "÷"): "画面上の ÷ キーに対応（表示記号は /）。",
    ("TV_REJECT", "除数", "ゼロ"): "構文は正しいが除算不可となる境界値。",
    ("TV_PATH", "拡張子", "大文字"): "小文字 .json と同等に受理する。",
    ("TV_MODEL", "右辺", "1"): "除数0は入力不備の通知（TV_REJECT）で確認する。",
    ("TV_SAVE", "既存モデル", "あり"): "モデルは全置換、ログは追記。",
    ("TV_STOP", "既存モデル", "あり"): "失敗前後のバイト列を比較する。",
}

SECTIONS = {
    vid: section
    for features in PLAN.values()
    for feature in features.values()
    for vid, section in feature.sections.items()
}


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
