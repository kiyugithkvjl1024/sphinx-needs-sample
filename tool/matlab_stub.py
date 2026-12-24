"""MATLAB の importSignals.m と同じ JSON ファイル入出力を持つスタブ。"""

import json
from pathlib import Path


def import_signals(request_path: Path, response_path: Path) -> None:
    request = json.loads(request_path.read_text(encoding="utf-8"))
    signals = request["signals"]
    response = {"count": len(signals), "signals": signals}
    response_path.write_text(json.dumps(response, ensure_ascii=False), encoding="utf-8")
