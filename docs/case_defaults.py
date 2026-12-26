"""共通入力を項目表で省略する。節固有の追加条件は項目の input_note に記載する。"""

DEFAULTS = {
    "formula": "8+2",
    "operator_name": "加算",
    "right_value": "2",
    "fault": "なし",
    "keys": "8+2",
    "selection": "未操作",
    "prior": "なし",
    "history": "なし",
    "response_kind": "正常",
    "path_kind": "絶対パス.json",
}


def extra_delta(item):
    return item["input_note"]
