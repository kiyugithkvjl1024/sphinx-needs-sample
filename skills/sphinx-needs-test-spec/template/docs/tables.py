"""need の原稿から、観点表・項目表・共通の値を文字列の表として組み立てる。

表の行はリストで表し、結合するセルは空欄にする。画面と報告書は同じ行を使う。
"""

from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import re
import tomllib

SETTINGS = tomllib.loads(Path(__file__).with_name("testspec.toml").read_text(encoding="utf-8"))
CONDITIONS = SETTINGS["condition"]
EXPECTATIONS = SETTINGS["expectation"]
# 条件と同じ名前の観点は、条件の値をそのまま観点の値に使う。
CONDITION_AXES = {field["label"]: key for key, field in CONDITIONS.items()}


@dataclass
class Section:
    view: dict
    items: list
    matrix: list
    conditions: list
    expectations: list
    cases: list
    # 「—」か試料の名前があり、共通設定と合わせて読むか。
    settings: bool


def parse(text):
    """「観点=値|値; 観点=値」を {観点: [値, 値]} にする。"""
    pairs = (part.partition("=") for part in (text or "").split(";") if part.strip())
    return {axis.strip(): [value.strip() for value in values.split("|")] for axis, _, values in pairs}


def parse_notes(text):
    """「観点=値=補足; 観点=値=補足」を読む。"""
    for entry in (text or "").split(";"):
        if entry.strip():
            parts = [part.strip() for part in entry.split("=", 2)]
            if len(parts) != 3:
                raise ValueError(f"notes は「観点=値=補足」の形で書く {entry.strip()}")
            yield parts


def marks(item, points):
    """項目が確認する観点の値を返す。"""
    found = parse(item["marks"])
    for axis in points:
        if axis in CONDITION_AXES and axis not in found:
            found[axis] = [item[CONDITION_AXES[axis]] or ""]
    return found


def combinations(values, points):
    """観点の順に並べた値の組。省略された観点は、その全値を指す。"""
    return set(product(*(values.get(axis, points[axis]) for axis in points)))


def order(need):
    """項目 No. を、桁数が違っても数の順に並べる。No. のない need どうしは同じ順位にする。"""
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", need.get("case_no") or "")]


def omissions(needs, vid):
    """観点の組み合わせを省略した記録。"""
    return [n for n in needs.values() if n["type"] == "waiver" and vid in n["waives"] and n["omits"]]


def row_notes(needs, view):
    """補足列の文。省略理由は、対象の行が最も少ない観点に1回だけ書く。"""
    notes = defaultdict(list)
    for waiver in omissions(needs, view["id"]):
        omitted = parse(waiver["omits"])
        axis = min(omitted, key=lambda name: len(omitted[name]))
        others = " × ".join(f"{name}「{'・'.join(values)}」" for name, values in omitted.items() if name != axis)
        for value in omitted[axis]:
            notes[axis, value].append((f"{others}との組み合わせを省略。" if others else "省略。") + waiver["reason"])
    for axis, value, text in parse_notes(view["notes"]):
        notes[axis, value].append(text)
    return notes


def show(field, value):
    return f"{value}{field.get('unit', '')}" if value else "未記入"


def split(fields, items):
    """項目ごとに違うフィールドと、全項目で同じフィールドに分ける。"""
    used = [key for key in fields if any(item[key] for item in items)]
    varying = [key for key in used if len({item[key] for item in items}) > 1]
    return varying, [key for key in used if key not in varying]


def build(needs, vid):
    """1つの節の観点表・項目表と、項目表の前に置く共通の値を作る。"""
    view = needs[vid]
    items = sorted((n for n in needs.values() if n["type"] == "test" and vid in n["covers"]), key=order)
    points = parse(view["points"])
    checked = [marks(item, points) for item in items]
    notes = row_notes(needs, view)
    # 行は計画した値から作る。項目から集めると、項目のない値が表から消える。
    matrix = [["観点", "値", *(item["case_no"] for item in items), "補足"]]
    for axis, values in points.items():
        for value in values:
            matrix.append([axis if value == values[0] else "", value,
                           *("○" if value in found.get(axis, ()) else "" for found in checked),
                           " ".join(notes[axis, value])])

    inputs, fixed = split(CONDITIONS, items)
    outputs, shared = split(EXPECTATIONS, items)
    if not outputs:
        outputs, shared = shared[:1], shared[1:]
    cases = [["No.", *spread("入力・条件", inputs), *spread("期待値", outputs)],
             ["", *(CONDITIONS[key]["label"] for key in inputs), *(EXPECTATIONS[key]["label"] for key in outputs)]]
    for item in items:
        cases.append([item["case_no"],
                      *("—" if item[key] == CONDITIONS[key].get("default") else show(CONDITIONS[key], item[key])
                        for key in inputs),
                      *(show(EXPECTATIONS[key], item[key]) for key in outputs)])
    return Section(
        view, items, matrix,
        [f"{CONDITIONS[key]['label']}　{show(CONDITIONS[key], items[0][key])}" for key in fixed
         if items[0][key] != CONDITIONS[key].get("default")],
        [f"{EXPECTATIONS[key]['label']}　{show(EXPECTATIONS[key], items[0][key])}" for key in shared],
        cases,
        any("—" in row for row in cases) or any("samples" in CONDITIONS[key] for key in inputs + fixed))


def spread(title, columns):
    """見出しを先頭の列に置き、残りを空欄にして結合を表す。"""
    return [title if index == 0 else "" for index in range(len(columns))]


def common_settings():
    """共通設定と試料の表。「—」が指す値、条件の準備のしかた、試料の中身を1か所に示す。"""
    fields = [field for field in CONDITIONS.values() if field.keys() & {"default", "note"}]
    rows = [["条件", "共通値", "備考"]]
    for field in fields:
        value = show(field, field["default"]) if "default" in field else "項目ごとに指定"
        rows.append([field["label"], value, field.get("note", "")])
    tables = [rows if any("note" in field for field in fields) else [row[:2] for row in rows]] if fields else []
    tables += [[[field["label"], "中身と作り方"], *field["samples"].items()]
               for field in CONDITIONS.values() if "samples" in field]
    return "\n\n".join(map(markdown, tables))


def escape(text):
    return "".join("\\" + char if char in "\\`*_[]<>|~&" else char for char in text)


def markdown(rows, ready=()):
    """行を Markdown の表にする。ready の列は書式を含むため、そのまま出す。"""
    def line(cells):
        return "| " + " | ".join(cells) + " |"

    body = [[value if index in ready else escape(value).replace("\n", "<br>") for index, value in enumerate(row)]
            for row in rows]
    return "\n".join([line(body[0]), line(["---"] * len(body[0])), *map(line, body[1:])])
