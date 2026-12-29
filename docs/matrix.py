"""観点カタログ、組み合わせ計画、両表の共通抽出。"""

from dataclasses import dataclass

EXPECTATIONS = {
    "UT_PARSE": {
        "exp_left": "左辺",
        "exp_symbol": "演算子",
        "exp_right": "右辺",
        "exp_error": "例外",
    },
    "UT_MODEL": {
        "exp_block": "演算ブロック",
        "exp_values": "定数 A・B",
        "exp_wires": "接続",
        "exp_layout": "座標",
    },
    "UT_RUN": {
        "exp_error": "例外",
        "exp_file": "出力ファイル",
        "exp_tail": "ログ末尾",
    },
    "TS_INPUT": {
        "exp_display": "式表示",
        "exp_path": "出力先",
        "exp_message": "生成時の通知",
        "exp_starts": "起動数",
    },
    "TS_MODEL": {
        "exp_block": "演算ブロック",
        "exp_values": "定数 A・B",
        "exp_wires": "接続",
        "exp_layout": "座標",
        "exp_preview": "画面の OP",
    },
    "TS_RUN": {
        "exp_message": "画面の応答",
        "exp_starts": "起動数",
        "exp_closed": "終了確認",
        "exp_file": "モデル",
        "exp_events": "ログ順序",
    },
    "TS_SESSION": {
        "exp_config": "相対パスの解決",
        "exp_timeout": "標準応答期限",
        "exp_controls": "生成中の操作",
        "exp_starts": "起動数",
        "exp_message": "画面の応答",
        "exp_window": "処理後の画面",
    },
}
EXPECTATION_FIELDS = {k: v for fields in EXPECTATIONS.values() for k, v in fields.items()}

AXES = {
    "action": ("生成中の操作", ("再生成", "閉じる")),
    "formula": ("入力式", ("0+0", "9999-9999", "0008/02", "10000+2", "8+00002", "8/00", "1.5+2", "8+2-1", "8+", "8/0")),
    "operator_name": ("演算", ("加算", "減算", "乗算", "除算")),
    "fault": ("障害", ("異常終了", "不正JSON", "ブロック欠落", "置換拒否", "ログ先がディレクトリ", "出力とログが同一")),
    "keys": ("操作列", (
        "1234567890",
        "8+",
        "8+2⌫",
        "8+2C",
        "8",
        "00",
        "8-",
        "8*",
        "8/",
        "⌫",
        "0⌫",
        "8+2⌫⌫",
        "C",
        "0C",
        "8+2CC",
    )),
    "selection": ("参照結果", ("別名を選択", "キャンセル")),
    "right_value": ("右辺", ("2", "1")),
    "prior": ("既存モデル", ("なし", "あり")),
    "history": ("既存ログ", ("なし", "あり")),
    "response_kind": ("スタブ応答", ("ブロック欠落", "応答停止")),
    "path_kind": ("出力先", ("相対パス", "拡張子.txt", "親なし", "拡張子.JSON")),
}


@dataclass(frozen=True)
class Section:
    axes: tuple[str, ...]
    required: tuple[tuple[str, ...], ...]

    def choices(self):
        labels = []
        for index, axis in enumerate(self.axes):
            values = dict.fromkeys(row[index] for row in self.required)
            labels.append(f"{AXES[axis][0]}（{' / '.join(values)}）")
        return " × ".join(labels)

    def __post_init__(self):
        if (not self.axes or len(set(self.axes)) != len(self.axes)
                or not self.required or len(set(self.required)) != len(self.required)):
            raise ValueError(f"観点または組み合わせが空・重複 {self}")
        for values in self.required:
            if any(v not in AXES[k][1] for k, v in zip(self.axes, values, strict=True)):
                raise ValueError(f"選択肢にない組み合わせ {values}")


@dataclass(frozen=True)
class Feature:
    kind: str
    prefix: str
    sections: dict[str, Section]


PLAN = {
    "REQ_INPUT": {
        "UT_PARSE": Feature("unit_spec", "U1", {
            "TV_LIMIT": Section(("formula",), (
                ("0+0",),
                ("9999-9999",),
                ("10000+2",),
                ("8+00002",),
            )),
            "TV_ZERO": Section(("formula",), (
                ("0008/02",),
                ("8/00",),
            )),
            "TV_SYNTAX": Section(("formula",), (
                ("1.5+2",),
                ("8+2-1",),
            )),
        }),
        "TS_INPUT": Feature("external_spec", "E1", {
            "TV_DIGIT": Section(("keys",), (
                ("1234567890",),
                ("8",),
                ("00",),
            )),
            "TV_OPERATOR": Section(("keys",), (
                ("8+",),
                ("8-",),
                ("8*",),
                ("8/",),
            )),
            "TV_DELETE": Section(("keys",), (
                ("8+2⌫",),
                ("⌫",),
                ("0⌫",),
                ("8+2⌫⌫",),
            )),
            "TV_CLEAR": Section(("keys",), (
                ("8+2C",),
                ("C",),
                ("0C",),
                ("8+2CC",),
            )),
            "TV_PICK": Section(("selection",), (
                ("別名を選択",),
                ("キャンセル",),
            )),
            "TV_REJECT": Section(("formula",), (
                ("8+",),
                ("10000+2",),
                ("8/0",),
            )),
        }),
    },
    "REQ_MODEL": {
        "UT_MODEL": Feature("unit_spec", "U2", {
            "TV_BLOCK": Section(("operator_name",), (
                ("加算",),
                ("減算",),
                ("乗算",),
                ("除算",),
            )),
        }),
        "TS_MODEL": Feature("external_spec", "E2", {
            "TV_MODEL": Section(("operator_name", "right_value"), (
                ("加算", "2"),
                ("減算", "2"),
                ("乗算", "2"),
                ("除算", "2"),
                ("除算", "1"),
            )),
        }),
    },
    "REQ_RUN": {
        "UT_RUN": Feature("unit_spec", "U3", {
            "TV_RESPONSE": Section(("fault",), (
                ("異常終了",),
                ("不正JSON",),
                ("ブロック欠落",),
            )),
            "TV_STORAGE": Section(("fault",), (
                ("置換拒否",),
                ("ログ先がディレクトリ",),
                ("出力とログが同一",),
            )),
        }),
        "TS_RUN": Feature("external_spec", "E3", {
            "TV_SAVE": Section(("prior", "history"), (
                ("なし", "なし"),
                ("あり", "あり"),
                ("あり", "なし"),
            )),
            "TV_STOP": Section(("response_kind", "prior"), (
                ("ブロック欠落", "なし"),
                ("ブロック欠落", "あり"),
                ("応答停止", "あり"),
            )),
            "TV_PATH": Section(("path_kind",), (
                ("相対パス",),
                ("拡張子.txt",),
                ("親なし",),
                ("拡張子.JSON",),
            )),
            "TV_WRITE": Section(("fault",), (("置換拒否",), ("出力とログが同一",))),
        }),
        "TS_SESSION": Feature("external_spec", "E4", {
            "TV_SESSION": Section(("action",), (("再生成",), ("閉じる",))),
        }),
    },
}


def select(needs, results, **kwargs):
    """同じ機能・節の観点表と項目表に共通の行を選ぶ。"""
    sid = kwargs["arg1"]
    vid = kwargs["arg2"]
    groups = {n["id"] for n in needs if n["type"] == "test_view" and n["in_spec"] == [sid]}
    for n in needs:
        if n["type"] != "test" or n["checks"] != [sid]:
            continue
        if vid in groups and n["covers"] == [vid]:
            results.append(n)


def condition_text(item, axes):
    """観点値を列順に記載し、項目固有の条件だけを末尾に補う。"""
    fields = [f"{AXES[key][0]}＝{item[key] or '未設定'}" for key in axes]
    note = item["input_note"]
    return "、".join(fields) + "。" + ("" if note == "—" else note)


def input_conditions(app, need, needs):
    """Sphinx-Needs の動的関数。所属不備は audit_cases.py が報告する。"""
    for features in PLAN.values():
        for feature in features.values():
            for vid, section in feature.sections.items():
                if need["covers"] == [vid]:
                    return condition_text(need, section.axes)
    return need["input_note"]


def expected_observations(app, need, needs):
    """項目詳細にも、項目表と同じ順で期待値を表示する。"""
    fields = EXPECTATIONS.get(need["checks"][0], {}) if need["checks"] else {}
    return " ／ ".join(f"{label}＝{need[key] or '未設定'}" for key, label in fields.items())
