"""キー操作で式を編集し、= で計算する。

python tool/calc.py KEYS HISTORY
"""

from pathlib import Path
import re
import sys


class CalcError(Exception):
    pass


def evaluate(expression):
    """整数・演算子・整数の式を計算する。整数は4桁まで受け付ける。"""
    match = re.fullmatch(r"([0-9]{1,4})([-+*/])([0-9]{1,4})", expression)
    if not match:
        raise CalcError("InvalidExpression")
    left, right = int(match[1]), int(match[3])
    if match[2] == "/":
        if right == 0:
            raise CalcError("DivisionByZero")
        return f"{left / right:g}"
    return str({"+": left + right, "-": left - right, "*": left * right}[match[2]])


def press(keys, history):
    """キーを順に処理し、最後の表示を返す。計算できた式だけを履歴に残す。"""
    display = ""
    for key in keys:
        if key == "⌫":
            display = display[:-1]
        elif key == "=":
            try:
                result = evaluate(display)
            except CalcError as error:
                display = str(error)
            else:
                with history.open("a", encoding="utf-8") as stream:
                    stream.write(f"{display}={result}\n")
                display = result
        else:
            display += key
    return display


if __name__ == "__main__":
    print(press(sys.argv[1], Path(sys.argv[2])))
