"""観点の選択肢と、機能ごとにレビューした必須の組み合わせ。項目No.は原稿側だけに置く。"""

from dataclasses import dataclass
from itertools import product


# 仕様ごとに項目表で読む順序と、全項目で照合する観測点を共通化する。
PROCESS = {
    "exp_exit": "終了コード", "exp_stdout": "標準出力",
    "exp_stderr": "標準エラー", "exp_json": "出力 JSON",
}
EXPECTATIONS = {
    "UT_CONFIG": {
        "exp_input": "入力パス", "exp_output": "出力パス", "exp_limit": "上限（整数）",
        "exp_backend": "バックエンド", "exp_error": "例外",
    },
    "UT_CSV": {"exp_rows": "読取結果", "exp_error": "例外"},
    "UT_STUB": {"exp_count": "count", "exp_signals": "signals"},
    "TS_IMPORT": PROCESS,
    "TS_OUTPUT": PROCESS,
}
EXPECTATION_FIELDS = {k: v for fields in EXPECTATIONS.values() for k, v in fields.items()}


# フィールド名 → (観点名, 選択肢)。同じ観点は複数の節で再利用できる。
AXES = {
    "path_mode": ("パス指定", ("相対", "絶対")),
    "limit_value": ("上限設定", ("1000", "ten", "1000→bad", "0", "-1", "1", "INIなし")),
    "csv_bom": ("BOM", ("なし", "あり")),
    "csv_columns": ("CSV列", ("3列", "Unit欠落")),
    "signal_count": ("信号数", ("0", "1", "3")),
    "payload": ("配列の形", ("空配列", "単一要素", "複数要素")),
    "row_count": ("入力行数", ("0", "1", "2", "3", "999", "1000", "1001")),
    "file_state": ("入力ファイル", ("なし", "異拡張子", "読取不可")),
    "csv_pattern": ("CSVの内容", ("ヘッダーのみ", "Name空", "DataType空", "Unit空",
                                "Name重複", "Comment列追加", "列順変更")),
    "backend_mode": ("バックエンド", ("stub", "matlab")),
    "output_dir": ("出力フォルダ", ("新規作成可", "書込不可", "新規作成不可")),
    "prior_output": ("既存出力", ("なし", "5件")),
    "launcher": ("起動経路", ("run.bat", "main.py")),
    "previous_run": ("直前の処理", ("なし", "必須列エラー")),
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


# 直積が必要な節と、判断の境界や操作順を選んで試す節を分ける。
PLAN = {
    "REQ_CSV_IMP": {
        "UT_CONFIG": Feature("unit_spec", "U1", {
            "TV_CONFIG": Section(("path_mode", "limit_value"), (("相対", "1000"), ("相対", "ten"))),
        }),
        "UT_CSV": Feature("unit_spec", "U2", {
            "TV_DOMAIN": Section(("csv_bom", "csv_columns"),
                                 tuple(product(AXES["csv_bom"][1], AXES["csv_columns"][1]))),
        }),
        "UT_STUB": Feature("unit_spec", "U3", {
            "TV_STUB": Section(("signal_count", "payload"),
                               (("0", "空配列"), ("1", "単一要素"), ("3", "複数要素"))),
        }),
        "TS_IMPORT": Feature("external_spec", "E1", {
            "TV_LIMIT": Section(("row_count", "prior_output"),
                                (("999", "なし"), ("1000", "なし"), ("1001", "5件"),
                                 ("999", "5件"), ("1000", "5件"))),
            "TV_FAULT": Section(("csv_columns", "prior_output"), (("Unit欠落", "5件"),)),
            "TV_BATCH": Section(("launcher", "limit_value"), (("run.bat", "1000→bad"),)),
            "TV_INPUT": Section(("file_state", "prior_output"),
                                (("なし", "5件"), ("異拡張子", "なし"), ("読取不可", "5件"))),
            "TV_CONTENT": Section(("csv_pattern", "row_count"),
                                  (("ヘッダーのみ", "0"), ("Name空", "1"), ("DataType空", "1"),
                                   ("Unit空", "1"), ("Name重複", "2"), ("Comment列追加", "1"),
                                   ("列順変更", "1"))),
            "TV_INI": Section(("limit_value", "row_count"),
                              (("0", "1"), ("-1", "1"), ("ten", "1"), ("INIなし", "1"),
                               ("1", "1"), ("1", "2"))),
            "TV_BACKEND": Section(("backend_mode", "row_count"), (("matlab", "1"),)),
        }),
        "TS_OUTPUT": Feature("external_spec", "E2", {
            "TV_STATE": Section(("previous_run", "prior_output", "row_count"),
                                (("なし", "5件", "3"), ("必須列エラー", "5件", "3"))),
            "TV_DEST": Section(("output_dir", "prior_output"),
                               (("新規作成可", "なし"), ("書込不可", "5件"), ("新規作成不可", "なし"))),
        }),
    }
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
    return "、".join(fields) + "。" + item["input_note"]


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
