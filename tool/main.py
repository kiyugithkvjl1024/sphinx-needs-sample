"""四則演算を入力し、MATLAB スタブでモデルを生成するデスクトップ GUI。"""

import argparse
import configparser
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tkinter import filedialog, font

if __package__:
    from . import engine
else:
    import engine


TOOL_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG = TOOL_DIR / "config.ini"
DEFAULT_OUTPUT = TOOL_DIR / "output/model.json"
DEFAULT_LOG = TOOL_DIR / "output/generation.jsonl"
ERRORS = {
    "InvalidExpression": "0～9999 の整数2つと演算子1つを入力してください。",
    "DivisionByZero": "0 で割ることはできません。",
    "InvalidPath": "出力先と拡張子を確認してください。",
    "StubError": "MATLAB スタブで生成できませんでした。",
    "Timeout": "MATLAB スタブが制限時間内に終了しませんでした。",
    "SaveError": "モデルを保存できませんでした。",
    "LogError": "実行ログへ書き込めませんでした。",
}


def load_config(path):
    path = Path(path).resolve()
    parser = configparser.ConfigParser(interpolation=None)
    with path.open(encoding="utf-8-sig") as source:
        parser.read_file(source)
    section = parser["model"]
    if not section["output"].strip() or not section["log"].strip():
        raise ValueError("output と log にはファイルパスを指定してください。")
    return ((path.parent / section["output"]).resolve(), (path.parent / section["log"]).resolve())


class App:
    def __init__(self, root, *, output=None, log=None, generate=engine.generate):
        self.root = root
        self.expression = tk.StringVar(root)
        self.output = tk.StringVar(root, str(DEFAULT_OUTPUT if output is None else output))
        self.status = tk.StringVar(root, "整数2つと演算子1つを入力してください。")
        self.log = Path(DEFAULT_LOG if log is None else log)
        self.generate = generate
        self.buttons = {}
        self.busy = False
        self.closing = False
        self.model = None
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.build_widgets()
        self.draw_preview()

    def enter_key(self, key):
        text = self.expression.get()
        if key == "C":
            self.expression.set("")
        elif key == "BS":
            self.expression.set(text[:-1])
        else:
            self.expression.set(text + key)

    def browse(self):
        current = Path(self.output.get() or DEFAULT_OUTPUT)
        selected = filedialog.asksaveasfilename(
            parent=self.root, title="モデルの保存先を指定", defaultextension=".json",
            filetypes=[("JSON モデル", "*.json")],
            initialdir=current.parent, initialfile=current.name,
        )
        if selected:
            self.output.set(selected)

    def start(self):
        if self.busy:
            return
        self.busy = True
        self.model = None
        self.draw_preview()
        self.status.set("生成中")
        self.set_busy_style()
        self.job = self.executor.submit(self.generate, self.expression.get(),
                                        self.output.get(), self.log)
        self.root.after(30, self.poll_generation)

    def poll_generation(self):
        if not self.job.done():
            self.root.after(30, self.poll_generation)
            return
        self.busy = False
        if self.closing:
            self.close()
            return
        try:
            self.model = self.job.result()
        except engine.GenerationError as error:
            self.status.set(f"{error.code}　{ERRORS.get(error.code, str(error))}")
        except Exception:
            self.status.set("UnexpectedError　生成処理中に予期しないエラーが発生しました。")
        else:
            self.status.set("生成完了")
        self.set_busy_style()
        self.draw_preview()

    def set_busy_style(self):
        state = tk.DISABLED if self.busy else tk.NORMAL
        for button in self.buttons.values():
            button.configure(state=state)
        self.output_entry.configure(state=state)

    def close(self):
        if self.busy:
            self.closing = True
            self.status.set("生成処理の終了を待っています。")
        else:
            self.executor.shutdown(wait=True)
            self.root.destroy()

    def build_widgets(self):
        self.root.title("四則演算モデル生成")
        self.root.geometry("960x660")
        self.root.minsize(820, 600)
        self.root.configure(bg="#eef3f7")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        family = font.nametofont("TkDefaultFont").actual("family")
        if "Noto Sans CJK JP" in font.families(self.root):
            family = "Noto Sans CJK JP"
        self.font_family = family

        header = tk.Frame(self.root, bg="#14273e", padx=24, pady=16)
        header.grid(row=0, column=0, sticky="ew")
        tk.Label(header, text="四則演算モデル生成", bg="#14273e", fg="white",
                 font=(family, 20, "bold"), anchor="w").pack(fill="x")
        tk.Label(header, text="式を入力すると、MATLAB スタブがブロックと配線のモデルを生成します。",
                 bg="#14273e", fg="#d4e3ed", font=(family, 10), anchor="w").pack(fill="x", pady=(4, 0))

        panels = tk.Frame(self.root, bg="#eef3f7")
        panels.grid(row=1, column=0, sticky="nsew", padx=24, pady=(18, 12))
        panels.rowconfigure(0, weight=1)
        panels.columnconfigure(1, weight=1)
        keypad = self.panel(panels)
        keypad.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        self.label(keypad, "式の入力", bold=True).grid(row=0, column=0, columnspan=4, sticky="w")
        display = tk.Entry(keypad, textvariable=self.expression, justify="right",
                           fg="#14273e", readonlybackground="#edf3f8", state="readonly",
                           font=(family, 23), width=13, relief="flat", highlightthickness=1,
                           highlightbackground="#d4dfe8", highlightcolor="#206085")
        display.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(8, 10), ipady=6)
        keys = ("7", "8", "9", "/", "4", "5", "6", "*",
                "1", "2", "3", "-", "0", "C", "BS", "+")
        labels = {"/": "÷", "*": "×", "BS": "削除"}
        for column in range(4):
            keypad.columnconfigure(column, weight=1, uniform="key")
        for row in range(2, 6):
            keypad.rowconfigure(row, weight=1, uniform="key")
        for index, key in enumerate(keys):
            row, column = divmod(index, 4)
            color = "#e4edf7" if key in "+-*/" else "#edf1f5" if key.isalpha() else "#f5f7fa"
            button = self.make_button(keypad, key, labels.get(key, key),
                                      lambda value=key: self.enter_key(value), bg=color, size=14)
            button.grid(row=row + 2, column=column, sticky="nsew", padx=2, pady=2)

        preview = self.panel(panels)
        preview.grid(row=0, column=1, sticky="nsew")
        preview.rowconfigure(1, weight=1)
        preview.columnconfigure(0, weight=1)
        self.label(preview, "モデルのプレビュー", bold=True).grid(row=0, column=0, sticky="w")
        self.preview = tk.Canvas(preview, width=400, height=218, bg="#f4f8fb",
                                 highlightthickness=1, highlightbackground="#d4dfe8")
        self.preview.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        self.preview.bind("<Configure>", lambda _event: self.draw_preview())

        settings = self.panel(self.root)
        settings.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 20))
        settings.columnconfigure(0, weight=1)
        self.label(settings, "出力先ファイル（JSON）", bold=True).grid(row=0, column=0, sticky="w")
        self.output_entry = tk.Entry(settings, textvariable=self.output, fg="#14273e",
                                     bg="white", relief="flat", highlightthickness=1,
                                     highlightbackground="#a9bdce", highlightcolor="#206085",
                                     font=(family, 10))
        self.output_entry.grid(row=1, column=0, sticky="ew", ipady=7, pady=(6, 8))
        self.make_button(settings, "browse", "参照…", self.browse).grid(
            row=1, column=1, sticky="ew", padx=(8, 0), pady=(6, 8))
        self.make_button(settings, "generate", "モデルを生成", self.start, primary=True).grid(
            row=1, column=2, sticky="ew", padx=(8, 0), pady=(6, 8))
        self.label(settings, "", variable=self.status, color="#174b66", bold=True).grid(
            row=2, column=0, columnspan=3, sticky="w")
        log_label = self.label(settings, f"ログ　{self.log}", color="#4c6075")
        log_label.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(4, 0))
        log_label.bind("<Configure>", lambda event: log_label.configure(wraplength=event.width))

    def panel(self, parent):
        return tk.Frame(parent, bg="white", padx=16, pady=12, highlightthickness=1,
                        highlightbackground="#d4dfe8")

    def label(self, parent, text, *, bold=False, color="#14273e", variable=None):
        return tk.Label(parent, text=text, textvariable=variable, anchor="w", justify="left",
                        bg="white", fg=color, font=(self.font_family, 11, "bold" if bold else "normal"))

    def make_button(self, parent, key, label, action, *, bg="#edf1f5", size=10, primary=False):
        button = tk.Button(
            parent, text=label, command=action, bg="#185a80" if primary else bg,
            fg="white" if primary else "#14273e", activebackground="#2777a0" if primary else "#cbdfea",
            activeforeground="white" if primary else "#14273e", disabledforeground="#7a8e9d",
            highlightbackground=parent.cget("bg"), highlightcolor="#206085", highlightthickness=2,
            relief="flat", cursor="hand2", font=(self.font_family, size, "bold"),
            takefocus=True, padx=8, pady=5,
        )
        self.buttons[key] = button
        return button

    def draw_preview(self):
        canvas = self.preview
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if not self.model:
            canvas.create_text(width / 2, height / 2,
                               text="生成したブロックと配線をここに表示します。",
                               fill="#4c6075", font=(self.font_family, 10))
            return
        scale = min(width / 460, height / 205)
        x0, y0 = (width - 400 * scale) / 2, (height - 180 * scale) / 2
        points = {block["id"]: (x0 + block["position"][0] * scale,
                               y0 + block["position"][1] * scale) for block in self.model["blocks"]}
        half_width, half_height = 49 * scale, 26 * scale
        for source, target in self.model["lines"]:
            target_id, _, port = target.partition(":")
            x1, y1 = points[source]
            x2, y2 = points[target_id]
            y2 += {"1": -11 * scale, "2": 11 * scale}.get(port, 0)
            center = (x1 + x2) / 2
            canvas.create_line(x1 + half_width, y1, center, y1, center, y2, x2 - half_width, y2,
                               arrow=tk.LAST, fill="#4b7184", width=2, tags="connection")
        for block in self.model["blocks"]:
            x, y = points[block["id"]]
            accent = block["id"] == "OP"
            canvas.create_rectangle(x - half_width, y - half_height, x + half_width, y + half_height,
                                    fill="#185a80" if accent else "white",
                                    outline="#185a80" if accent else "#7d99ad", width=2, tags="block")
            label = block["type"]
            if "value" in block:
                label += "\n" + str(block["value"])
            canvas.create_text(x, y, text=label, justify="center", fill="white" if accent else "#14273e",
                               font=(self.font_family, 10, "bold"), tags="block-label")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    arguments = parser.parse_args(argv)
    try:
        output, log = load_config(arguments.config)
        if arguments.config.resolve() == DEFAULT_CONFIG and (output == DEFAULT_OUTPUT or log == DEFAULT_LOG):
            DEFAULT_OUTPUT.parent.mkdir(exist_ok=True)
    except (OSError, ValueError, KeyError, configparser.Error) as error:
        parser.error(f"INI の設定を確認してください。 {error}")
    root = tk.Tk()
    App(root, output=output, log=log)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
