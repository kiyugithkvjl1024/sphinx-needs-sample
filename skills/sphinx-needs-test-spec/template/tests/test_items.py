"""項目の原稿を読み、書かれた条件で実行した観測値を、期待値のすべてと照合する。"""

from pathlib import Path
import re
import subprocess
import sys
import tomllib

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tool"))
import calc

SYMBOLS = {"加算": "+", "減算": "-", "乗算": "*", "除算": "/"}
SAMPLES = tomllib.loads((ROOT / "docs/testspec.toml").read_text(encoding="utf-8"))["condition"]["file"]["samples"]


def read_items():
    """1行1フィールドの test 原稿を、そのまま辞書にする。"""
    source = (ROOT / "docs/items.md").read_text(encoding="utf-8")
    return [dict(re.findall(r"^:(\w+): (.+)$", body, re.M))
            for body in re.findall(r"^```\{test\} [^\n]+\n(.*?)^```$", source, re.M | re.S)]


def observe_function(item):
    try:
        return {"exp_return": calc.evaluate(item["expression"])}
    except calc.CalcError as error:
        return {"exp_return": str(error)}


def observe_command(item, folder):
    history, source = folder / "history.txt", folder / "source.txt"
    history.write_text("1+1=2\n" * int(item["history"]), encoding="utf-8")
    if "file" in item:
        source.write_text(SAMPLES[item["file"]], encoding="utf-8")
        keys = ["--file", source]
    elif "operator" in item:
        keys = [item["left"] + SYMBOLS[item["operator"]] + item["right"] + "="]
    else:
        keys = [item.get("keys") or item["expression"] + "="]
    # 応答しないときは、期限で打ち切って実行エラーにする。
    done = subprocess.run([sys.executable, ROOT / "tool/calc.py", *keys, history],
                          capture_output=True, encoding="utf-8", timeout=30)
    shown = done.stdout.splitlines()
    return {
        **({"exp_rows": "、".join(shown)} if "file" in item else {"exp_display": shown[0] or "空"}),
        "exp_history": str(len(history.read_text(encoding="utf-8").splitlines())),
        "exp_exit": str(done.returncode),
    }


@pytest.mark.parametrize("item", read_items(), ids=lambda item: item["id"])
def test_item(item, tmp_path):
    expected = {key: value for key, value in item.items() if key.startswith("exp_")}
    unit = item["case_no"].startswith("U")
    assert (observe_function(item) if unit else observe_command(item, tmp_path)) == expected
