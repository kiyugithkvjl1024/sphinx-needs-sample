"""項目原稿の観点値でテストし、観測した全フィールドを期待値と照合する。"""

import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tool import engine, matlab_stub
from gui_driver import EDIT_VIEWS, OPERATORS, observe_gui

ITEMS = ROOT / "docs/items.md"


def read_cases(path):
    """1行1フィールドの test 原稿を、追加ライブラリなしで読み込む。"""
    rows = {}
    fields = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("```{test} ") and fields is None:
            fields = {"title": line.removeprefix("```{test} ")}
        elif fields is not None and line == "```":
            cid = fields.get("id", "")
            if not re.fullmatch(r"TC_[A-Z0-9_]+", cid) or cid in rows:
                raise ValueError(f"{path}:{number} 項目IDの欠落・重複・書式不備 {cid}")
            if not any(k.startswith("exp_") for k in fields):
                raise ValueError(f"{cid} 期待値なし")
            rows[cid] = fields
            fields = None
        elif fields is not None:
            key, sep, value = line[1:].partition(":")
            if not (line.startswith(":") and sep and value.strip()) or key in fields:
                raise ValueError(f"{path}:{number} 不正なフィールド {line}")
            fields[key] = value.strip()
    if fields is not None or not rows:
        raise ValueError("項目が空または閉じられていません")
    return rows


def observe_model(test, model):
    """実装の組立関数を正解に流用せず、各端子・座標・定数を検査する。"""
    test.assertEqual(set(model), {"blocks", "lines"})
    blocks = model["blocks"]
    test.assertEqual([b["id"] for b in blocks], ["A", "B", "OP", "Y"])
    a, b, op, y = blocks
    test.assertEqual([a["type"], b["type"], y["type"]], ["Constant", "Constant", "Outport"])
    test.assertIs(type(a["value"]), int)
    test.assertIs(type(b["value"]), int)
    test.assertEqual(model["lines"], [["A", "OP:1"], ["B", "OP:2"], ["OP", "Y"]])
    test.assertEqual([x["position"] for x in blocks], [[40, 40], [40, 140], [200, 90], [360, 90]])
    return dict(exp_block=op["type"], exp_values=f"{a['value']}・{b['value']}",
                exp_wires="規定の3本", exp_layout="規定位置")


def observe_fault(test, fault):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        output, log = folder / "model.json", folder / "log.jsonl"
        before = b'{"original":true}'
        output.write_bytes(before)
        scripts = {"異常終了": "raise SystemExit(1)", "不正JSON": "print('bad')",
                   "ブロック欠落": "print('{}')"}
        options = {}
        if fault in scripts:
            stub = folder / "fault.py"
            stub.write_text(scripts[fault], encoding="utf-8")
            options["stub"] = stub
        elif fault == "ログ先がディレクトリ":
            log.mkdir()
        elif fault == "出力とログが同一":
            log = output
        else:
            test.assertEqual(fault, "置換拒否")
            test.enterContext(patch.object(Path, "replace", side_effect=PermissionError))
        with test.assertRaises(engine.GenerationError) as raised:
            engine.generate("8+2", str(output), log, **options)
        test.assertEqual(output.read_bytes(), before)
        test.assertFalse(set(folder.iterdir()) - {output, log, folder / "fault.py"})
        event = "記録なし"
        if log != output and log.is_file():
            last = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
            test.assertEqual(last["code"], raised.exception.code)
            event = last["event"]
        return dict(exp_error=raised.exception.code, exp_file="保持", exp_tail=event)


def observe_unit(test, item):
    if item["checks"] == "UT_PARSE":
        try:
            left, op, right = engine.parse_expression(item["formula"])
        except engine.GenerationError as exc:
            return dict(exp_left="なし", exp_symbol="なし", exp_right="なし", exp_error=exc.code)
        return dict(exp_left=str(left), exp_symbol=op, exp_right=str(right), exp_error="なし")
    if item["checks"] == "UT_MODEL":
        return observe_model(test, matlab_stub.build_model(8, OPERATORS[item["operator_name"]], 2))
    test.assertEqual(item["checks"], "UT_RUN")
    return observe_fault(test, item["fault"])


class UnitTests(unittest.TestCase):
    """関数単位のテスト。"""


class ExternalTests(unittest.TestCase):
    """電卓画面から操作し、表示・ファイル・子プロセスを観測する。"""


def make_test(item, observe):
    def run(test):
        expected = {k: v for k, v in item.items() if k.startswith("exp_")}
        note = "—"
        if item["checks"] == "UT_RUN" or item["covers"] == "TV_WRITE":
            note = "既存モデルあり"
        elif item.get("response_kind") == "応答停止":
            note = "期限0.2秒"
        test.assertEqual(item["input_note"], note, "ドライバーが適用する追加条件と不一致")
        actual = observe(test, {k: v for k, v in item.items() if k not in expected})
        test.assertEqual(expected, actual, item["id"])
    run.__doc__ = item["case_no"] + "　" + item["title"]
    return run


# 実行できる入力の種類を節単位で登録する。新しい節の未実装を見逃さない。
DRIVERS = {
    "UT_PARSE": ("TV_LIMIT", "TV_ZERO", "TV_SYNTAX"),
    "UT_MODEL": ("TV_BLOCK",),
    "UT_RUN": ("TV_RESPONSE", "TV_STORAGE"),
    "TS_INPUT": (*EDIT_VIEWS, "TV_PICK", "TV_REJECT"),
    "TS_MODEL": ("TV_MODEL",),
    "TS_RUN": ("TV_SAVE", "TV_STOP", "TV_PATH", "TV_WRITE"),
    "TS_SESSION": ("TV_SESSION",),
}
for cid, row in read_cases(ITEMS).items():
    if row["covers"] not in DRIVERS.get(row["checks"], ()):
        raise ValueError(f"{cid} に対応するテスト処理がありません")
    cls, driver = (UnitTests, observe_unit) if row["checks"].startswith("UT_") else (ExternalTests, observe_gui)
    setattr(cls, "test_" + cid, make_test(row, driver))
del cls, driver, row, cid
