"""実入力から検証対象の同値クラスを求める。項目番号には依存しない。"""

from itertools import product

from matrix import AXES, EXPECTATIONS


# 具体的な試験値と、それが代表する区分を分ける。1入力で複数の観点を確認できる。
CLASSES = {
    "TV_LIMIT": {
        "0+0": (("整数の境界", "最小"),),
        "9999-9999": (("整数の境界", "最大"),),
        "10000+2": (("桁超過", "左辺"),),
        "8+00002": (("桁超過", "右辺"), ("先頭ゼロ", "桁数に算入")),
    },
    "TV_ZERO": {
        "0008/02": (("先頭ゼロ", "非ゼロの値"),),
        "8/00": (("先頭ゼロ", "除数ゼロ"),),
    },
    "TV_SYNTAX": {
        "1.5+2": (("構文違反", "小数"),),
        "8+2-1": (("構文違反", "演算子複数"),),
    },
    "TV_RESPONSE": {
        "異常終了": (("プロセス", "終了失敗"),),
        "不正JSON": (("応答の妥当性", "構文不正"),),
        "ブロック欠落": (("応答の妥当性", "構造不正"),),
    },
    "TV_STORAGE": {
        "置換拒否": (("保存", "置換不可"),),
        "ログ先がディレクトリ": (("ログ先", "種別不正"),),
        "出力とログが同一": (("ログ先", "モデルと競合"),),
    },
    "TV_PICK": {
        "別名を選択": (("選択の終了方法", "確定"),),
        "キャンセル": (("選択の終了方法", "取消"),),
    },
    "TV_REJECT": {
        "8+": (("式の構造", "右辺欠落"),),
        "10000+2": (("整数の範囲", "上限超過"),),
        "8/0": (("除数", "ゼロ"),),
    },
    "TV_PATH": {
        "相対パス": (("パス形式", "相対"), ("拡張子", "小文字"), ("親フォルダ", "あり")),
        "拡張子.txt": (("パス形式", "絶対"), ("拡張子", "対象外"), ("親フォルダ", "あり")),
        "親なし": (("パス形式", "絶対"), ("親フォルダ", "なし"), ("拡張子", "小文字")),
        "拡張子.JSON": (("パス形式", "絶対"), ("拡張子", "大文字"), ("親フォルダ", "あり")),
    },
}


EDIT_ACTIONS = {
    "TV_DIGIT": "数字入力",
    "TV_OPERATOR": "演算キー",
    "TV_DELETE": "削除",
    "TV_CLEAR": "クリア",
}


def edit_class(keys):
    """編集は操作前の表示と末尾の編集キーの回数で判定する。"""
    if keys.isdigit():
        count = "1回" if len(keys) == 1 else "同じ数字を連続" if len(set(keys)) == 1 else "異なる数字を連続"
        return ("数字入力", count)
    last = keys[-1]
    if last in "+-*/":
        return ("演算キー", "÷" if last == "/" else last)
    before = keys.rstrip(last)
    size = "空" if not before else "1文字" if len(before) == 1 else "複数文字"
    return ({"⌫": "削除", "C": "クリア"}[last], size, f"{len(keys) - len(before)}回")


def edit_candidates(vid):
    action = EDIT_ACTIONS[vid]
    if action == "数字入力":
        yield from product((action,), ("1回", "異なる数字を連続", "同じ数字を連続"))
    elif action == "演算キー":
        yield from product((action,), ("+", "-", "*", "÷"))
    else:
        yield from product((action,), ("空", "1文字", "複数文字"), ("1回", "2回"))


def classify(vid, axes, values):
    if vid in EDIT_ACTIONS:
        action, value, *count = edit_class(values[0])
        if count:
            return ((action + "前の表示", value), (action + "回数", count[0]))
        return ((action, value),)
    if vid in CLASSES:
        return CLASSES[vid][values[0]]
    # 演算、除数、既存モデル・ログの有無などは元から観点値である。
    return tuple((AXES[key][0], value) for key, value in zip(axes, values, strict=True))


def matrix_groups(vid, section, items):
    """計画から行を確定した後、観点値ごとに該当する項目へ印を付ける。"""
    groups = {}
    for values in section.required:
        for axis, value in classify(vid, section.axes, values):
            groups.setdefault(axis, {}).setdefault(value, [])
    if vid in EDIT_ACTIONS:
        # 既存の項目番号を保ったまま、状態は小さい順に並べる。
        for axis, choices in groups.items():
            order = ("空", "1文字", "複数文字") if axis.endswith("前の表示") else ("1回",)
            groups[axis] = {key: choices[key] for key in (*order, *choices) if key in choices}
    for item in items:
        values = tuple(item[key] for key in section.axes)
        marks = classify(vid, section.axes, values) if values in section.required else ()
        for axis, choices in groups.items():
            for value, matches in choices.items():
                matches.append((axis, value) in marks)
    return groups


# 項目表には差のある観測点と最低1列の期待値を表示し、共通の条件と期待値は表の前に分けて示す。
KEY_LEGENDS = {
    "TV_DELETE": "キー表記　⌫ は1字削除キー",
    "TV_CLEAR": "キー表記　C はクリアキー",
    "TV_OPERATOR": "キー表記　画面の × キーは *、÷ キーは / で表記",
}


NOTE_FIELDS = {"exp_starts", "exp_closed", "exp_message"}
LABELS = {"exp_message": "生成時の通知", "exp_parse_summary": "戻り値／例外"}

NOTE_LABELS = {
    "exp_controls": "全ボタンと出力先パス欄",
    "exp_timeout": "スタブの標準応答期限",
    "exp_config": "モデルとログの保存先",
    "input_note": "事前条件",
    "exp_values": "定数ブロック A・B の値",
    "exp_wires": "ブロック間の接続",
    "exp_layout": "ブロックの配置座標",
    "exp_preview": "プレビュー画面の演算ブロック表示",
    "exp_file": "出力先モデルファイル",
    "exp_tail": "ログの末尾イベント",
    "exp_display": "画面の式表示",
    "exp_path": "出力先パス欄",
    "exp_message": "生成時の画面通知",
    "exp_starts": "スタブの起動回数",
    "exp_closed": "スタブ子プロセスの終了確認",
    "exp_events": "ログの記録順序",
}

NOTE_VALUE_TEXTS = {
    "exp_config": {"INI基準": "INI のあるフォルダを基準に相対パスを解決"},
    "input_note": {
        "既存モデルあり": "実行前に既存モデルファイルを配置",
        "期限0.2秒": "応答期限を0.2秒に短縮（標準は10秒）",
    },
    "exp_wires": {
        "規定の3本": "規定の3本（定数A→OP第1端子、定数B→OP第2端子、OP→出力Y）",
    },
    "exp_layout": {
        "規定位置": "規定位置（A (40,40)、B (40,140)、OP (200,90)、Y (360,90)）",
    },
    "exp_file": {
        "保持": "既存モデルのバイト列を変更せず保持",
        "新規": "出力先にモデル JSON を新規作成",
        "全置換": "既存モデルを新しいモデル JSON で全置換",
        "未作成": "モデルファイルを作成しない",
    },
    "exp_tail": {
        "error": "末尾に error と理由コードを記録",
        "記録なし": "ログを記録しない",
    },
    "exp_path": {
        "既定": "既定の出力先（共通設定の model.json）を維持",
        "別名": "参照で選択した別名パスに更新",
    },
    "exp_message": {
        "SaveError": "SaveError（モデルの保存失敗）を表示",
        "生成完了": "「生成完了」を表示",
        "InvalidExpression": "InvalidExpression（式の書式・桁数エラー）を表示",
        "DivisionByZero": "DivisionByZero（ゼロ除算エラー）を表示",
        "InvalidPath": "InvalidPath（出力先パス不正エラー）を表示",
        "StubError": "StubError（スタブ異常応答エラー）を表示",
        "Timeout": "Timeout（応答期限超過エラー）を表示",
    },
    "exp_starts": {
        "0": "0回（起動しない）",
        "1": "1回（別プロセスで1回起動）",
    },
    "exp_closed": {
        "回収済み": "終了後に親プロセスが終了状態を回収済み",
        "起動なし": "起動しないため回収対象なし",
    },
    "exp_events": {
        "正常": "正常（start → generated → close → saved の順で記録）",
        "追記・正常": "追記・正常（既存ログの末尾に start → generated → close → saved を追記）",
        "異常": "異常（start → close → error の順で記録）",
        "入力拒否": "入力拒否（error のみ記録）",
    },
}


def _note_value(key, value):
    if mapped := NOTE_VALUE_TEXTS.get(key, {}).get(value):
        return mapped
    if key == "exp_values" and "・" in value:
        left, right = value.split("・", 1)
        return f"A＝{left}、B＝{right}"
    if key == "exp_display":
        return "空欄（文字なし）" if value == "空" else f"「{value}」を表示"
    return value


def item_value(item, key):
    """解析結果の観測点を表示時だけ1セルにまとめる。"""
    if key != "exp_parse_summary":
        return item[key]
    if item["exp_error"] != "なし":
        return item["exp_error"]
    return f"({item['exp_left']}, {item['exp_symbol']}, {item['exp_right']})"


def preview_matches_block(sid, items):
    return sid == "TS_MODEL" and bool(items) and all(
        item["exp_preview"] and item["exp_preview"] == item["exp_block"] for item in items
    )


def item_columns(sid, items):
    if not items:
        return []
    if sid == "UT_PARSE":
        return ["exp_parse_summary"]
    matching_preview = preview_matches_block(sid, items)
    candidates = [key for key in EXPECTATIONS[sid]
                  if key not in NOTE_FIELDS and not (key == "exp_preview" and matching_preview)]
    varying = [key for key in candidates if len({item[key] for item in items}) > 1]
    if varying:
        return varying
    return candidates[:1] or list(EXPECTATIONS[sid])[:1]


def _group_values(items, key):
    groups = {}
    for item in items:
        value = item_value(item, key)
        if key == "input_note" and value == "—":
            continue
        groups.setdefault(value, []).append(item["case_no"])
    return groups


def _format_groups(items, key, title, groups):
    parts = []
    for value, numbers in groups.items():
        text = _note_value(key, value)
        if len(numbers) == len(items):
            parts.append(text)
        else:
            sep = "" if text.startswith("「") else " "
            parts.append(f"{'・'.join(numbers)} は{sep}{text}")
    label = NOTE_LABELS.get(key, LABELS.get(key, title))
    return (label + "　" if label else "") + "、".join(parts)


def _no_generation(sid, items):
    if "exp_message" not in EXPECTATIONS[sid] or "exp_message" in item_columns(sid, items):
        return False
    groups = _group_values(items, "exp_message")
    return list(groups) == ["操作なし"]


def condition_notes(sid, items):
    """項目表の前に示す共通の条件を返す。"""
    if sid == "TS_SESSION":
        yield "作業フォルダとは別のフォルダに INI を置き、モデルとログを相対パスで指定"
    groups = _group_values(items, "input_note")
    if groups:
        yield _format_groups(items, "input_note", "", groups)
    if _no_generation(sid, items):
        yield "生成操作　実行しない（編集・ファイル選択のみ）"


def expectation_notes(sid, items):
    """項目表の前に示す共通の期待値を返す。"""
    shown = item_columns(sid, items)
    expectations = (
        [("exp_parse_summary", LABELS["exp_parse_summary"])]
        if sid == "UT_PARSE" else EXPECTATIONS[sid].items()
    )
    for key, title in expectations:
        if key in shown:
            continue
        if key == "exp_preview" and preview_matches_block(sid, items):
            label = NOTE_LABELS.get(key, title)
            yield f"{label}　保存した演算ブロック（OP）名と一致"
            continue
        groups = _group_values(items, key)
        if key == "exp_message" and list(groups) == ["操作なし"]:
            continue
        if groups:
            yield _format_groups(items, key, title, groups)


def notes(sid, items):
    """条件と期待値の注記をまとめて返す。"""
    yield from condition_notes(sid, items)
    yield from expectation_notes(sid, items)
