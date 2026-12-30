"""実行した版と環境を JUnit XML に記録する。report.py は、現在の版と一致する結果だけを取り込む。"""

import json
from pathlib import Path
import platform
import subprocess
import sys

import pytest

AUDIT = Path(__file__).resolve().parent.parent / "docs/audit.py"
# 報告書の「実行環境」。結果に影響するライブラリの版や、画面が実物か仮想かもここに足す。
ENVIRONMENT = f"{platform.system()}、Python {platform.python_version()}"


def current_scope():
    """docs/ のモジュールがテスト対象と同じ名前でも混ざらないように、別のプロセスで求める。"""
    return json.loads(subprocess.check_output([sys.executable, AUDIT, "--scope"]))


# テスト対象を読み込む前に求める。
STARTED = current_scope()


@pytest.fixture(scope="session", autouse=True)
def record_run(record_testsuite_property):
    record_testsuite_property("environment", ENVIRONMENT)
    for key, value in STARTED.items():
        record_testsuite_property(key, value)
    yield
    # 実行中に変わったときは終了時の版も残す。2つの版が並んだ結果は取り込まれない。
    for key, value in current_scope().items():
        if value != STARTED[key]:
            record_testsuite_property(key, value)
