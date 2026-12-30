# GUI を操作する外部テスト

例は Python と Tk で書く。代替してよい境界、期限、仮想画面と実画面の分け方は、ほかの画面ツールキットでも同じである。

## 1. 代替してよい境界

| 対象 | 扱い |
|---|---|
| ツール自身のボタン・入力欄・一覧・ダイアログ、イベント処理、ファイル、子プロセス | 実物を動かす。処理の関数を直接呼ばない |
| OS のファイル選択・通知ダイアログ、外部のシステム | 戻り値だけを代替する。ツールが渡した文面は記録し、期待値と照合する |
| OS のダイアログの表示、文字切れ、拡大率、日本語入力、ドラッグ＆ドロップ、配布する実行ファイルの起動 | 実画面で確かめる。確かめないなら `waiver` に書く |

代替したものは `testspec.toml` の `policy` に書き、相手ごとに `waiver` を1件作る。`waives` は、代替した相手を呼び出す実装（`IMP_`）を指す。実画面で確かめなかったことは、画面を作る実装を指す `waiver` に分けて書く。仕様（`SP_`）を指すと、承認した後は、その仕様の外部テスト項目が全部なくなっても監査が指摘しなくなる。

````markdown
```{waiver} OS のファイル選択ダイアログ
:id: WV_DIALOG
:waives: IMP_QUEUE
:reason: OS が表示するダイアログは応答を待って止まるため、戻り値を代替した。
:risk: ダイアログの表示、初期フォルダ、拡張子の絞り込みの不具合は検出できない。
:alternative: 選択後の一覧を E1-01〜E1-04 で確認する。
:review_when: ダイアログの呼び出し方を変えたとき。
:approval: 未承認
```
````

## 2. イベントループと期限

`mainloop()` を呼ぶとテストに戻らない。画面を `update()` で動かしながら、期限まで終わりを待つ。

```python
import time
import tkinter as tk

import pytest

from tool import gui


@pytest.fixture
def window():
    """項目ごとに新しい画面を開き、終わったら閉じる。"""
    window = tk.Tk()
    yield window
    window.destroy()


def wait(window, finished, seconds=10):
    """期限を過ぎたら不合格にして、次の項目へ進む。"""
    deadline = time.monotonic() + seconds
    while not finished():
        if time.monotonic() > deadline:
            pytest.fail(f"{seconds}秒以内に終わらない")
        window.update()
        time.sleep(0.01)


def observe_window(paths, window, monkeypatch):
    """実行ボタンを1回押し、一覧と通知を観測する。"""
    notices, errors = [], []
    # コールバックの例外は Tk が表示するだけなので、集めないと見逃す。
    window.report_callback_exception = lambda kind, error, trace: errors.append(error)
    # 代替していないダイアログが開くと、応答を待って止まる。通知は全種類を代替する。
    monkeypatch.setattr(gui.filedialog, "askopenfilenames", lambda **options: tuple(map(str, paths)))
    for name in ("showinfo", "showwarning", "showerror"):
        monkeypatch.setattr(gui.messagebox, name, lambda title, text, **options: notices.append(text))
    app = gui.App(window)
    app.add_button.invoke()
    app.run_button.invoke()
    wait(window, lambda: errors or not app.busy)
    assert not errors
    return {
        "exp_rows": "、".join(app.tree.set(row, "status") for row in app.tree.get_children()) or "なし",
        "exp_notice": "、".join(notices) or "なし",
    }
```

「はい」「いいえ」を聞くダイアログは、答えを項目の条件にして、その値を返す。ツール自身のモーダルなダイアログは代替しない。開くボタンを押す前に `window.after(100, 操作)` を予約し、ダイアログの中のボタンを押す。

## 3. 仮想画面で動かす

画面のない Linux では Xvfb を使う。`-a` は空いている画面番号を選ぶ。

```sh
xvfb-run -a python -m pytest tests --junitxml=_build/junit.xml
```

`tests/conftest.py` の `ENVIRONMENT` に、ツールキットの版と、仮想画面か実画面かを足す。

```python
ENVIRONMENT = f"{platform.system()}、Python {platform.python_version()}、Tk {tkinter.TkVersion}、仮想画面（Xvfb）"
```

仮想画面での合格を、実画面や別の OS で確かめたことにしない。Windows などの実機で流すときは同じ版の原稿と実装を置き、できた XML を取り込む。
