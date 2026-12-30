"""キー操作で式を編集し、= で計算する。

python tool/calc.py KEYS HISTORY
python tool/calc.py --file FILE HISTORY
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


def press_file(source, history):
    """1行に1つ書かれた式を上から順に計算し、式ごとの表示を返す。"""
    return [press(line + "=", history) for line in source.read_text(encoding="utf-8").splitlines()]


if __name__ == "__main__":
    if sys.argv[1] == "--file":
        print(*press_file(Path(sys.argv[2]), Path(sys.argv[3])), sep="\n")
    else:
        print(press(sys.argv[1], Path(sys.argv[2])))
