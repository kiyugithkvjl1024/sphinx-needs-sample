"""題材ツールの単体検証とプロセスを起動する外部検証。"""

import csv
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tool.main import load_config, read_signals
from tool.matlab_stub import import_signals


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tool"
ITEMS = ROOT / "docs" / "items.md"
COLUMNS = ("Name", "DataType", "Unit")


def signals(count):
    return [
        {"Name": f"信号_{index}", "DataType": "double", "Unit": "V"}
        for index in range(count)
    ]


def response(rows):
    return {"count": len(rows), "signals": rows}


def read_expectations(path):
    """この原稿の test ブロックから、一行の期待値フィールドを取り出す。"""
    items = {}
    fields = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("```{test} ") and fields is None:
            fields = {}
        elif fields is not None and line == "```":
            item_id = fields.pop("id", "")
            if not re.fullmatch(r"TC_[A-Z0-9_]+", item_id) or item_id in items or not fields:
                raise ValueError(f"{path}:{number} 項目ID・期待値の欠落または重複 {item_id!r}")
            items[item_id] = fields
            fields = None
        elif fields is not None and line.startswith((":id:", ":exp_")):
            field, _, value = line[1:].partition(":")
            if not re.fullmatch(r"id|exp_[a-z_]+", field) or not value.strip() or field in fields:
                raise ValueError(f"{path}:{number} 期待値フィールドが不正または重複 {line!r}")
            fields[field] = value.strip()
    if fields is not None or not items:
        raise ValueError(f"{path}: テスト項目が空、または閉じられていません")
    return items


def combine_observations(first, second):
    """同じ観測点の結果を実行順に並べる。"""
    if first.keys() != second.keys():
        raise ValueError("2回の実行で観測点が異なります")
    return {key: f"{first[key]} → {second[key]}" for key in first}


class ToolTestCase(unittest.TestCase):
    def setUp(self):
        self.observations_checked = False
        temp = tempfile.TemporaryDirectory(prefix="signal tool ")
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve() / "設定 例"
        self.project.mkdir()
        self.cwd = self.project.parent / "起動 元"
        self.cwd.mkdir()
        self.config = self.project / "取込 設定.ini"
        self.source = self.project / "入力 信号.csv"
        self.output = self.project / "生成 結果" / "信号 一覧.json"

    def tearDown(self):
        self.assertTrue(self.observations_checked, f"{self.id()} 観測結果の照合が行われていません")

    def assert_observations(self, **observed):
        # 照合中の失敗はこのメソッドが報告し、tearDown で重複させない。
        self.observations_checked = True
        item_id = self.id().rsplit(".", 1)[-1].removeprefix("test_")
        expected = read_expectations(ITEMS)
        self.assertIn(item_id, expected)
        item = expected[item_id]
        self.assertEqual(observed.keys(), item.keys(), f"{item_id} 観測点の過不足")
        for field, expected_value in item.items():
            self.assertEqual(observed[field], expected_value, f"{item_id} {field}")

    def write_ini(self, max_rows="1000"):
        self.config.write_text(
            "[import]\n"
            f"input={self.source.name}\n"
            f"output={self.output.relative_to(self.project).as_posix()}\n"
            f"max_rows={max_rows}\nbackend=stub\n",
            encoding="utf-8",
        )

    def write_csv(self, rows, columns=COLUMNS, encoding="utf-8"):
        with self.source.open("w", encoding=encoding, newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(columns)
            writer.writerows([row[column] for column in columns] for row in rows)


class UnitTests(ToolTestCase):
    def test_TC_COL_VALID(self):
        """BOM 付きの正常な CSV を読み込み、全項目を保持する。"""
        rows = signals(1)
        self.write_csv(rows, encoding="utf-8-sig")
        self.assert_csv_rows(rows)

    def test_TC_COL_PLAIN(self):
        """BOM なしの正常な CSV を読み込み、全項目を保持する。"""
        rows = signals(1)
        self.write_csv(rows)
        self.assert_csv_rows(rows)

    def assert_csv_rows(self, rows):
        actual = read_signals(self.source, 1000)
        self.assertEqual(actual, rows)
        self.assert_observations(exp_rows=f"入力と一致（{len(actual)}件）", exp_error="なし")

    def assert_csv_rejected(self):
        with self.assertRaisesRegex(ValueError, r"^CsvMissingColumn: Unit$") as raised:
            read_signals(self.source, 1000)
        self.assert_observations(exp_rows="対象外", exp_error=str(raised.exception))

    def test_TC_COL_MISSING(self):
        """Unit 列を欠く CSV を必須列欠落として拒否する。"""
        self.write_csv(signals(1), columns=("Name", "DataType"))
        self.assert_csv_rejected()

    def test_TC_COL_BOM_MISSING(self):
        """BOM 付きでも Unit 列を欠く CSV は必須列欠落として拒否する。"""
        self.write_csv(signals(1), columns=("Name", "DataType"), encoding="utf-8-sig")
        self.assert_csv_rejected()

    def test_TC_INI(self):
        """INI から設定値の型と、設定ファイル基準の相対パスを取得する。"""
        self.write_ini()
        config = load_config(self.config)
        self.assertEqual(config.input, self.source)
        self.assertEqual(config.output, self.output)
        self.assertIs(type(config.max_rows), int)
        self.assert_observations(
            exp_input="INI基準", exp_output="INI基準", exp_limit=str(config.max_rows),
            exp_backend=config.backend, exp_error="なし",
        )

    def test_TC_INI_BAD(self):
        """整数として解釈できない max_rows を設定不備として拒否する。"""
        self.write_ini(max_rows="ten")
        with self.assertRaises(ValueError) as raised:
            load_config(self.config)
        self.assert_observations(
            exp_input="対象外", exp_output="対象外", exp_limit="対象外", exp_backend="対象外",
            exp_error=str(raised.exception).partition(":")[0],
        )

    def assert_stub_response(self, rows):
        request = self.project / "要求.json"
        result = self.project / "応答.json"
        request.write_text(json.dumps({"signals": rows}, ensure_ascii=False), encoding="utf-8")
        import_signals(request, result)
        actual = json.loads(result.read_text(encoding="utf-8"))
        self.assertIs(type(actual["count"]), int)
        self.assertEqual(actual, response(rows))
        self.assert_observations(exp_count=str(actual["count"]), exp_signals="入力順に全件一致")

    def test_TC_STUB_EMPTY(self):
        """スタブが0件の JSON 要求に対し、件数0と空配列を返す。"""
        self.assert_stub_response([])

    def test_TC_STUB(self):
        """スタブが1件の JSON 要求に対し、件数と配列を含む応答を返す。"""
        self.assert_stub_response(signals(1))

    def test_TC_STUB_MULTI(self):
        """スタブが3件の JSON 要求に対し、件数と入力順の全件を返す。"""
        self.assert_stub_response(signals(3))


class ExternalTests(ToolTestCase):
    def setUp(self):
        super().setUp()
        self.write_ini()

    def run_tool(self):
        if os.name == "nt":
            # /s は /c 引数を包む外側の引用符だけを外す。
            command = f'cmd.exe /d /v:off /s /c ""{TOOL / "run.bat"}" --config "{self.config}""'
        else:
            command = [sys.executable, str(TOOL / "main.py"), "--config", str(self.config)]
        return subprocess.run(command, cwd=self.cwd, capture_output=True, timeout=30)

    def seed_output(self):
        self.output.parent.mkdir()
        original = json.dumps(response(signals(5)), ensure_ascii=False).encode("utf-8")
        self.output.write_bytes(original)
        return original

    def observe_process(self, result, json_observation):
        stdout = result.stdout.decode("ascii", errors="replace")
        return {
            "exp_exit": str(result.returncode),
            "exp_stdout": stdout.removesuffix("\n").removesuffix("\r") or "空",
            "exp_stderr": result.stderr.partition(b":")[0].decode("ascii", errors="replace") or "空",
            "exp_json": json_observation,
        }

    def observe_success(self, rows):
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        actual = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertIs(type(actual["count"]), int)
        self.assertEqual(actual, response(rows))
        return self.observe_process(result, f"入力と一致（{actual['count']}件）")

    def observe_rejection(self, original):
        result = self.run_tool()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(self.output.read_bytes(), original)
        return self.observe_process(result, "バイト単位で保持")

    def test_TC_ROWS_999(self):
        """上限直前の999件を起動経路から取り込み、出力全体を照合する。"""
        rows = signals(999)
        self.write_csv(rows)
        self.assert_observations(**self.observe_success(rows))

    def test_TC_ROWS_1000(self):
        """上限ちょうどの1000件を取り込み、出力全体を照合する。"""
        rows = signals(1000)
        self.write_csv(rows)
        self.assert_observations(**self.observe_success(rows))

    def test_TC_ROWS_1001(self):
        """上限超過を拒否し、既存出力をバイト単位で保持する。"""
        original = self.seed_output()
        self.write_csv(signals(1001))
        self.assert_observations(**self.observe_rejection(original))

    def test_TC_MISSING_COL(self):
        """必須列欠落を拒否し、既存出力をバイト単位で保持する。"""
        original = self.seed_output()
        self.write_csv(signals(10), columns=("Name", "DataType"))
        self.assert_observations(**self.observe_rejection(original))

    def test_TC_RECOVER(self):
        """異常終了後に同じ出力先へ正常データ3件を取り込み、出力を全置換する。"""
        original = self.seed_output()
        self.write_csv(signals(10), columns=("Name", "DataType"))
        first = self.observe_rejection(original)
        rows = signals(3)
        self.write_csv(rows)
        self.assert_observations(**combine_observations(first, self.observe_success(rows)))

    def test_TC_REPLACE(self):
        """正常な CSV を取り込み、既存の5件を新しい3件で全置換する。"""
        self.seed_output()
        rows = signals(3)
        for row in rows:
            row["Name"] = f"新規_{row['Name']}"
        self.write_csv(rows)
        self.assert_observations(**self.observe_success(rows))

    @unittest.skipUnless(os.name == "nt", "Windows の cmd.exe とバッチ実行が必要")
    def test_TC_BATCH(self):
        """cmd.exe でバッチを起動し、設定引数の受け渡しと正常・異常の終了コードの伝達を確認する。"""
        rows = signals(1)
        self.write_csv(rows)
        first = self.observe_success(rows)
        original = self.output.read_bytes()
        self.write_ini(max_rows="bad")
        self.assert_observations(**combine_observations(first, self.observe_rejection(original)))
