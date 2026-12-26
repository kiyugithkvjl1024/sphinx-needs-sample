"""Tk のウィジェット、子プロセス、保存ファイルから外部テストの観測値を得る。"""

from contextlib import chdir
from functools import partial
import gc
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import time
import tkinter as tk
from unittest.mock import patch

from tool import engine, main


OPERATORS = {"加算": "+", "減算": "-", "乗算": "*", "除算": "/"}
KEYSTROKES = {
    "1234567890": tuple("1234567890"),
    "8+2-3*4/1": tuple("8+2-3*4/1"),
    "8+2 後に削除": ("8", "+", "2", "BS"),
    "8+2 後にクリア": ("8", "+", "2", "C"),
}
ORIGINAL_MODEL = b'{"original": true}\r\n'
ORIGINAL_LOG = b'{"event":"previous"}\n'
PATH_KINDS = {
    "相対パス": Path("relative.json"),
    "拡張子.txt": Path("model.txt"),
    "親なし": Path("missing/model.json"),
    "拡張子.JSON": Path("model.JSON"),
}


def open_tk(test):
    try:
        return tk.Tk()
    except tk.TclError as error:
        if "display" not in str(error).lower():
            raise
        test.skipTest(f"Tk のディスプレイが必要です ({error})")


def press(app, keys):
    for key in keys:
        app.buttons[key].invoke()


def generate(test, app, *, try_again=False):
    app.buttons["generate"].invoke()
    test.assertTrue(app.busy)
    if try_again:
        test.assertEqual(app.buttons["generate"].cget("state"), "disabled")
        app.buttons["generate"].invoke()
    deadline = time.monotonic() + 15
    while app.busy and time.monotonic() < deadline:
        app.root.update()
        if app.busy:
            time.sleep(0.01)
    test.assertFalse(app.busy, "GUI の生成が完了しませんでした")
    test.assertEqual(app.buttons["generate"].cget("state"), "normal")
    return app.status.get().partition("　")[0]


def events(log):
    if not log.exists():
        return []
    return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]


def check_processes(test, processes, journal):
    launched = [entry["pid"] for entry in journal if entry["event"] == "start"]
    closed = [entry["pid"] for entry in journal if entry["event"] == "close"]
    test.assertEqual(launched, [process.pid for process in processes])
    test.assertEqual(closed, launched)
    for process in processes:
        test.assertIsNotNone(process.returncode, "子プロセスが回収されていません")
        test.assertEqual(process.poll(), process.returncode)
    return "回収済み" if processes else "起動なし"


def observe_input(test, app, item, initial, alternate, processes):
    view = item["covers"]
    message = "操作なし"
    app_initial_status = app.status.get()
    test.assertEqual(app.expression.get(), "")
    test.assertEqual(Path(app.output.get()), initial)
    test.assertEqual(len(processes), 0)
    if view == "TV_KEYS":
        press(app, KEYSTROKES[item["keys"]])
    elif view == "TV_PICK":
        press(app, "8+2")
        selection = str(alternate) if item["selection"] == "別名を選択" else ""
        with patch.object(main.filedialog, "asksaveasfilename", return_value=selection) as dialog:
            app.buttons["browse"].invoke()
        dialog.assert_called_once()
    else:
        press(app, item["formula"])
        message = generate(test, app)
        test.assertEqual(events(app.log), [{"event": "error", "code": message}])
    if message == "操作なし":
        test.assertEqual(app.status.get(), app_initial_status)
        test.assertEqual(events(app.log), [])
    current = Path(app.output.get())
    test.assertFalse(initial.exists())
    test.assertFalse(alternate.exists())
    check_processes(test, processes, events(app.log))
    return {
        "exp_display": app.expression.get() or "空",
        "exp_path": {initial: "既定", alternate: "別名"}.get(current, str(current)),
        "exp_message": message,
        "exp_starts": str(len(processes)),
    }


def observe_model_gui(test, app, item, output, processes, replaced):
    from test_tool import observe_model

    press(app, "8" + OPERATORS[item["operator_name"]] + item["right_value"])
    test.assertEqual(generate(test, app), "生成完了")
    journal = events(app.log)
    check_processes(test, processes, journal)
    test.assertEqual(len(processes), 1)
    test.assertEqual([entry["event"] for entry in journal], ["start", "generated", "close", "saved"])
    test.assertEqual(Path(journal[-1]["path"]), output)
    test.assertEqual(replaced, [(output, True)])
    test.assertEqual(len(app.preview.find_withtag("block")), 4)
    test.assertEqual(len(app.preview.find_withtag("connection")), 3)
    labels = [app.preview.itemcget(node, "text") for node in app.preview.find_withtag("block-label")]
    test.assertEqual(len(labels), 4)
    result = observe_model(test, json.loads(output.read_text(encoding="utf-8")))
    test.assertCountEqual(
        labels, ["Constant\n8", f"Constant\n{item['right_value']}", result["exp_block"], "Outport"],
    )
    return {**result, "exp_preview": labels[2]}


def check_model_saved(test, output):
    model = json.loads(output.read_text(encoding="utf-8"))
    test.assertEqual(model, {
        "blocks": [
            {"id": "A", "type": "Constant", "value": 8, "position": [40, 40]},
            {"id": "B", "type": "Constant", "value": 2, "position": [40, 140]},
            {"id": "OP", "type": "Add", "position": [200, 90]},
            {"id": "Y", "type": "Outport", "position": [360, 90]},
        ],
        "lines": [["A", "OP:1"], ["B", "OP:2"], ["OP", "Y"]],
    })


def observe_run(test, app, item, output, processes, replaced):
    original = item.get("prior") == "あり"
    history = item.get("history") == "あり"
    if original:
        output.write_bytes(ORIGINAL_MODEL)
    if history:
        app.log.write_bytes(ORIGINAL_LOG)

    press(app, "8+2")
    message = generate(test, app, try_again=item["covers"] == "TV_SAVE")
    journal = events(app.log)
    if history:
        test.assertTrue(app.log.read_bytes().startswith(ORIGINAL_LOG))
        test.assertEqual(journal[0], {"event": "previous"})
        journal = journal[1:]

    closed = check_processes(test, processes, journal)
    names = [entry["event"] for entry in journal]
    if names == ["start", "generated", "close", "saved"]:
        test.assertEqual(len(processes), 1)
        test.assertEqual(replaced, [(output, True)])
        test.assertEqual(Path(journal[-1]["path"]), output)
        check_model_saved(test, output)
        file_status = "全置換" if original else "新規"
        log_status = "追記・正常" if history else "正常"
    else:
        test.assertEqual(replaced, [])
        test.assertEqual(journal[-1]["code"], message)
        if names == ["start", "close", "error"]:
            test.assertEqual(len(processes), 1)
            log_status = "異常"
        else:
            test.assertEqual(names, ["error"])
            test.assertEqual(len(processes), 0)
            log_status = "入力拒否"
        if original:
            test.assertEqual(output.read_bytes(), ORIGINAL_MODEL)
            file_status = "保持"
        else:
            test.assertFalse(output.exists())
            file_status = "未作成"
        test.assertFalse(app.preview.find_withtag("block"))
    return dict(exp_message=message, exp_starts=str(len(processes)), exp_closed=closed,
                exp_file=file_status, exp_events=log_status)


def fixture_generator(item, folder):
    if item["covers"] != "TV_STOP":
        return engine.generate
    script = folder / "response.py"
    if item["response_kind"] == "応答停止":
        script.write_text("import time\ntime.sleep(60)\n", encoding="utf-8")
        return partial(engine.generate, stub=script, timeout=0.2)
    script.write_text('print(\'{"blocks": [], "lines": []}\')\n', encoding="utf-8")
    return partial(engine.generate, stub=script)


def observe(test, item, folder):
    view = item["covers"]
    output = folder / "model.json"
    alternate = folder / "別名 モデル.json"
    if view == "TV_PATH":
        kind = PATH_KINDS[item["path_kind"]]
        output = kind if item["path_kind"] == "相対パス" else folder / kind
    root = open_tk(test)
    try:
        app = main.App(root, output=output, log=folder / "run.jsonl", generate=fixture_generator(item, folder))
        root.update()
        processes = []
        replaced = []
        popen = subprocess.Popen
        replace = Path.replace

        def record_start(*args, **kwargs):
            process = popen(*args, **kwargs)
            processes.append(process)
            return process

        def record_replace(source, target):
            # poll() を呼ばず、保存を始める前に親が終了コードを回収済みか見る。
            replaced.append((Path(target), bool(processes) and
                             all(process.returncode is not None for process in processes)))
            return replace(source, target)

        with (patch.object(engine.subprocess, "Popen", side_effect=record_start),
              patch.object(Path, "replace", autospec=True, side_effect=record_replace)):
            if view in ("TV_KEYS", "TV_PICK", "TV_REJECT"):
                return observe_input(test, app, item, output, alternate, processes)
            if view == "TV_MODEL":
                return observe_model_gui(test, app, item, output, processes, replaced)
            return observe_run(test, app, item, output, processes, replaced)
    finally:
        if "app" in locals():
            app.executor.shutdown(wait=True)
        root.destroy()


def observe_gui(test, item):
    """原稿の入力値から実 GUI を操作する。期待値フィールドは参照しない。"""
    try:
        with TemporaryDirectory(prefix="model gui ") as temporary:
            folder = Path(temporary).resolve()
            with chdir(folder):
                return observe(test, item, folder)
    finally:
        # Tk の参照を持つ循環オブジェクトは次の生成スレッドが始まる前に回収する。
        gc.collect()
