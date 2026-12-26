"""演算ブロックのモデルを返す MATLAB スタブ。標準入出力で JSON を交換する。"""

import json
import sys


OPERATORS = {"+": "Add", "-": "Subtract", "*": "Multiply", "/": "Divide"}


def build_model(left: int, op: str, right: int) -> dict:
    return {
        "blocks": [
            {"id": "A", "type": "Constant", "value": left, "position": [40, 40]},
            {"id": "B", "type": "Constant", "value": right, "position": [40, 140]},
            {"id": "OP", "type": OPERATORS[op], "position": [200, 90]},
            {"id": "Y", "type": "Outport", "position": [360, 90]},
        ],
        "lines": [["A", "OP:1"], ["B", "OP:2"], ["OP", "Y"]],
    }


if __name__ == "__main__":
    request = json.load(sys.stdin)
    json.dump(build_model(request["left"], request["operator"], request["right"]), sys.stdout)
