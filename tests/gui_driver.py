"""Tk のウィジェット、子プロセス、保存ファイルから外部テストの観測値を得る。"""

from contextlib import chdir
from functools import partial
import gc
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Event
import time
import tkinter as tk
from unittest.mock import patch

from tool import engine, main


OPERATORS = {"加算": "+", "減算": "-", "乗算": "*", "除算": "/"}
EDIT_VIEWS = ("TV_DIGIT", "TV_OPERATOR", "TV_DELETE", "TV_CLEAR")
EDIT_KEYS = {"⌫": "BS"}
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
    if view in EDIT_VIEWS:
        press(app, (EDIT_KEYS.get(key, key) for key in item["keys"]))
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


def observe_write_fault(test, app, item, output, processes, replaced):
    output.write_bytes(ORIGINAL_MODEL)
    press(app, "8+2")
    message = generate(test, app)
    test.assertEqual(output.read_bytes(), ORIGINAL_MODEL)
    test.assertFalse(app.preview.find_withtag("block"))
    if item["fault"] == "置換拒否":
        journal = events(app.log)
        closed = check_processes(test, processes, journal)
        test.assertEqual([entry["event"] for entry in journal], ["start", "generated", "close", "error"])
        test.assertEqual(journal[-1]["code"], message)
        test.assertEqual(replaced, [(output, True)])
        test.assertEqual(set(output.parent.iterdir()), {output, app.log})
        log_status = "保存失敗"
    else:
        test.assertEqual(app.log, output)
        closed = check_processes(test, processes, [])
        test.assertEqual(replaced, [])
        log_status = "記録なし"
    return dict(exp_message=message, exp_starts=str(len(processes)), exp_closed=closed,
                exp_file="保持", exp_events=log_status)


def observe_session(test, app, item, output, processes, replaced, reached, release, timeouts, destroyed):
    controls = [*app.buttons.values(), app.output_entry]
    press(app, "8+2")
    app.buttons["generate"].invoke()
    try:
        test.assertTrue(reached.wait(5), "スタブが応答待ちに入りませんでした")
        test.assertTrue(app.busy)
        test.assertTrue(all(control.cget("state") == "disabled" for control in controls))
        if item["action"] == "閉じる":
            app.root.tk.call(app.root.protocol("WM_DELETE_WINDOW"))
            app.root.update()
            test.assertFalse(destroyed.is_set())
            test.assertFalse(output.exists())
            message = app.status.get()
        else:
            test.assertEqual(item["action"], "再生成")
            app.buttons["generate"].invoke()
            app.root.update()
    finally:
        release.set()

    deadline = time.monotonic() + 15
    while app.busy and not destroyed.is_set() and time.monotonic() < deadline:
        app.root.update()
        if app.busy:
            time.sleep(0.01)
    test.assertFalse(app.busy, "GUI の生成が完了しませんでした")
    if item["action"] == "閉じる":
        test.assertTrue(destroyed.is_set(), "生成完了後に画面が閉じませんでした")
        window = "終了"
    else:
        test.assertFalse(destroyed.is_set())
        test.assertTrue(all(control.cget("state") == "normal" for control in controls))
        message = app.status.get()
        window = "操作可能"

    journal = events(app.log)
    check_processes(test, processes, journal)
    test.assertEqual([entry["event"] for entry in journal], ["start", "generated", "close", "saved"])
    test.assertEqual(Path(journal[-1]["path"]), output)
    test.assertEqual(replaced, [(output, True)])
    test.assertEqual(len(timeouts), 1)
    check_model_saved(test, output)
    return dict(exp_config="INI基準", exp_timeout=f"{timeouts[0]}秒", exp_controls="すべて無効",
                exp_starts=str(len(processes)), exp_message=message, exp_window=window)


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
    log = folder / "run.jsonl"
    fault = item.get("fault") if view == "TV_WRITE" else None
    if fault == "出力とログが同一":
        log = output
    if view == "TV_SESSION":
        # 作業フォルダと INI のフォルダを分け、出力とログの基準を観測する。
        config_dir = folder / "settings"
        config_dir.mkdir()
        config = config_dir / "config.ini"
        config.write_text("[model]\noutput = model.json\nlog = run.jsonl\n", encoding="utf-8")
        output, log = main.load_config(config)
        test.assertEqual(output, config_dir / "model.json")
        test.assertEqual(log, config_dir / "run.jsonl")

    root = open_tk(test)
    destroyed = Event()

    def record_destroy(event):
        if event.widget == root:
            destroyed.set()

    root.bind("<Destroy>", record_destroy)
    try:
        app = main.App(root, output=output, log=log, generate=fixture_generator(item, folder))
        root.update()
        processes = []
        replaced = []
        popen = subprocess.Popen
        replace = Path.replace
        reached, release = Event(), Event()
        timeouts = []

        def record_start(*args, **kwargs):
            process = popen(*args, **kwargs)
            processes.append(process)
            if view == "TV_SESSION":
                communicate = process.communicate

                def record_timeout(data, *, timeout):
                    # 本物のスタブを起動したまま GUI 操作を待ち、同じ期限で応答を受ける。
                    timeouts.append(timeout)
                    reached.set()
                    if not release.wait(10):
                        raise RuntimeError("GUI テストの操作が完了しませんでした")
                    return communicate(data, timeout=timeout)

                process.communicate = record_timeout
            return process

        def record_replace(source, target):
            # poll() を呼ばず、保存を始める前に親が終了コードを回収済みか見る。
            replaced.append((Path(target), bool(processes) and
                             all(process.returncode is not None for process in processes)))
            if fault == "置換拒否" and Path(target) == output:
                raise PermissionError("テストによる置換拒否")
            return replace(source, target)

        with (patch.object(engine.subprocess, "Popen", side_effect=record_start),
              patch.object(Path, "replace", autospec=True, side_effect=record_replace)):
            if item["checks"] == "TS_INPUT":
                return observe_input(test, app, item, output, alternate, processes)
            if view == "TV_MODEL":
                return observe_model_gui(test, app, item, output, processes, replaced)
            if view == "TV_WRITE":
                return observe_write_fault(test, app, item, output, processes, replaced)
            if view == "TV_SESSION":
                return observe_session(test, app, item, output, processes, replaced,
                                       reached, release, timeouts, destroyed)
            return observe_run(test, app, item, output, processes, replaced)
    finally:
        if "app" in locals():
            app.executor.shutdown(wait=True)
        if not destroyed.is_set():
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
