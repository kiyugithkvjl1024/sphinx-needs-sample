"""テストの共通設定と、項目表で観点列に収まらない変更点。"""

COLUMNS = ("Name", "DataType", "Unit")
NORMAL_SIGNAL = {"Name": "信号_0", "DataType": "double", "Unit": "V"}
DEFAULTS = {
    "path_mode": "相対",
    "limit_value": "1000",
    "csv_bom": "なし",
    "csv_columns": f"{len(COLUMNS)}列",
    "signal_count": "1",
    "payload": "単一要素",
    "row_count": "1",
    "file_state": "読取可能な .csv",
    "csv_pattern": "正常",
    "backend_mode": "stub",
    "output_dir": "新規作成可",
    "prior_output": "なし",
    "previous_run": "なし",
    "launcher": "環境に応じた起動",
}

# 各節の観点列だけでは分からない差分を、表示順に依存しない項目 ID で補う。
EXTRA_DELTAS = {
    "TC_MISSING_COL": "データ10行",
    "TC_BATCH": "初回の出力を残して再実行",
    "TC_INPUT_TXT": "拡張子を .txt に変更",
    "TC_CSV_DUP_NAME": "2行目は1行目と同名、Unit は A",
    "TC_CSV_EXTRA": "Comment に「補足」を設定",
    "TC_CSV_ORDER": "Unit、Name、DataType の順",
    "TC_REPLACE": "各信号名の先頭に「新規_」を付加",
    "TC_RECOVER": "初回は Unit 列なしの10行。同じ出力先で再実行",
}


def extra_delta(item):
    # INI の節だけは既存出力が観点列にない。異常時の保護対象を明記する。
    if item["id"] in {"TC_LIMIT_ZERO", "TC_LIMIT_NEGATIVE", "TC_LIMIT_TEXT",
                      "TC_INI_MISSING", "TC_LIMIT_ONE_OVER"}:
        return "既存出力5件"
    return EXTRA_DELTAS.get(item["id"], "—")
