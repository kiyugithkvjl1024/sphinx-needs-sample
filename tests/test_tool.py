"""題材ツールの単体検証とプロセスを起動する外部検証。"""

import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tool.main import load_config, read_signals
from tool.matlab_stub import import_signals


TOOL = Path(__file__).resolve().parents[1] / "tool"
COLUMNS = ("Name", "DataType", "Unit")


def signals(count):
    return [
        {"Name": f"信号_{index}", "DataType": "double", "Unit": "V"}
        for index in range(count)
    ]


def response(rows):
    return {"count": len(rows), "signals": rows}


class ToolTestCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="signal tool ")
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve() / "設定 例"
        self.project.mkdir()
        self.cwd = self.project.parent / "起動 元"
        self.cwd.mkdir()
        self.config = self.project / "取込 設定.ini"
        self.source = self.project / "入力 信号.csv"
        self.output = self.project / "生成 結果" / "信号 一覧.json"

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
        self.assertEqual(read_signals(self.source, 1000), rows)

    def test_TC_COL_PLAIN(self):
        """BOM なしの正常な CSV を読み込み、全項目を保持する。"""
        rows = signals(1)
        self.write_csv(rows)
        self.assertEqual(read_signals(self.source, 1000), rows)

    def test_TC_COL_MISSING(self):
        """Unit 列を欠く CSV を必須列欠落として拒否する。"""
        self.write_csv(signals(1), columns=("Name", "DataType"))
        with self.assertRaisesRegex(ValueError, "CsvMissingColumn"):
            read_signals(self.source, 1000)

    def test_TC_COL_BOM_MISSING(self):
        """BOM 付きでも Unit 列を欠く CSV は必須列欠落として拒否する。"""
        self.write_csv(signals(1), columns=("Name", "DataType"), encoding="utf-8-sig")
        with self.assertRaisesRegex(ValueError, r"^CsvMissingColumn: Unit$"):
            read_signals(self.source, 1000)

    def test_TC_INI(self):
        """INI から設定値の型と、設定ファイル基準の相対パスを取得する。"""
        self.write_ini()
        config = load_config(self.config)
        self.assertEqual(config.input, self.source)
        self.assertEqual(config.output, self.output)
        self.assertIs(type(config.max_rows), int)
        self.assertEqual(config.max_rows, 1000)
        self.assertEqual(config.backend, "stub")

    def test_TC_INI_BAD(self):
        """整数として解釈できない max_rows を設定不備として拒否する。"""
        self.write_ini(max_rows="ten")
        with self.assertRaisesRegex(ValueError, "ConfigError"):
            load_config(self.config)

    def assert_stub_response(self, rows):
        request = self.project / "要求.json"
        result = self.project / "応答.json"
        request.write_text(json.dumps({"signals": rows}, ensure_ascii=False), encoding="utf-8")
        import_signals(request, result)
        self.assertEqual(json.loads(result.read_text(encoding="utf-8")), response(rows))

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

    def assert_success(self, rows):
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"count={len(rows)}".encode("ascii"), result.stdout)
        self.assertIn(b"backend=stub", result.stdout)
        self.assertEqual(json.loads(self.output.read_text(encoding="utf-8")), response(rows))

    def assert_rejected(self, error_id, original):
        result = self.run_tool()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(error_id, result.stderr)
        self.assertEqual(self.output.read_bytes(), original)

    def test_TC_ROWS_999(self):
        """上限直前の999件を起動経路から取り込み、出力全体を照合する。"""
        rows = signals(999)
        self.write_csv(rows)
        self.assert_success(rows)

    def test_TC_ROWS_1000(self):
        """上限ちょうどの1000件を取り込み、出力全体を照合する。"""
        rows = signals(1000)
        self.write_csv(rows)
        self.assert_success(rows)

    def test_TC_ROWS_1001(self):
        """上限超過を拒否し、既存出力をバイト単位で保持する。"""
        original = self.seed_output()
        self.write_csv(signals(1001))
        self.assert_rejected(b"CsvRowLimitExceeded", original)

    def test_TC_MISSING_COL(self):
        """必須列欠落を拒否し、既存出力をバイト単位で保持する。"""
        original = self.seed_output()
        self.write_csv(signals(10), columns=("Name", "DataType"))
        self.assert_rejected(b"CsvMissingColumn", original)

    def test_TC_RECOVER(self):
        """異常終了後に同じ出力先へ正常データ3件を取り込み、出力を全置換する。"""
        original = self.seed_output()
        self.write_csv(signals(10), columns=("Name", "DataType"))
        self.assert_rejected(b"CsvMissingColumn", original)
        rows = signals(3)
        self.write_csv(rows)
        self.assert_success(rows)

    def test_TC_REPLACE(self):
        """正常な CSV を取り込み、既存の5件を新しい3件で全置換する。"""
        self.seed_output()
        rows = signals(3)
        for row in rows:
            row["Name"] = f"新規_{row['Name']}"
        self.write_csv(rows)
        self.assert_success(rows)

    @unittest.skipUnless(os.name == "nt", "Windows の cmd.exe とバッチ実行が必要")
    def test_TC_BATCH(self):
        """cmd.exe でバッチを起動し、設定引数の受け渡しと正常・異常の終了コードの伝達を確認する。"""
        rows = signals(1)
        self.write_csv(rows)
        self.assert_success(rows)
        original = self.output.read_bytes()
        self.write_ini(max_rows="bad")
        self.assert_rejected(b"ConfigError", original)
