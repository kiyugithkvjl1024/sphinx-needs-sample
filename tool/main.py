"""架空の信号定義 CSV を読み、MATLAB と同じ契約の JSON へ変換する。"""

import argparse
import configparser
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

if __package__:
    from .matlab_stub import import_signals
else:
    from matlab_stub import import_signals


TOOL_DIR = Path(__file__).resolve().parent
COLUMNS = ("Name", "DataType", "Unit")
MAX_ROWS = 1000


@dataclass(frozen=True)
class Config:
    input: Path
    output: Path
    max_rows: int
    backend: str


def load_config(path: Path) -> Config:
    parser = configparser.ConfigParser(interpolation=None)
    try:
        with path.open(encoding="utf-8-sig") as source:
            parser.read_file(source)
        section = parser["import"]
        input_value, output_value = section["input"], section["output"]
        if not input_value or not output_value:
            raise ValueError("input and output are required")
        input_path = (path.parent / input_value).resolve()
        output_path = (path.parent / output_value).resolve()
        if output_path in (input_path, path.resolve()):
            raise ValueError("output must differ from input and config")
        max_rows = int(section["max_rows"])
        if not 1 <= max_rows <= MAX_ROWS:
            raise ValueError(f"max_rows must be between 1 and {MAX_ROWS}")
        backend = section["backend"]
        if backend not in ("stub", "matlab"):
            raise ValueError("backend must be stub or matlab")
    except (OSError, configparser.Error, KeyError, ValueError) as exc:
        raise ValueError(f"ConfigError: {exc}") from exc
    return Config(input_path, output_path, max_rows, backend)


def read_signals(path: Path, max_rows: int) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        headers = reader.fieldnames or []
        missing = [name for name in COLUMNS if name not in headers]
        if missing:
            raise ValueError(f"CsvMissingColumn: {', '.join(missing)}")
        if len(set(headers)) != len(headers):
            raise ValueError("CsvInvalidRow: duplicate column names")
        signals = []
        for number, row in enumerate(reader, 1):
            if number > max_rows:
                raise ValueError(f"CsvRowLimitExceeded: limit is {max_rows}")
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CsvInvalidRow: wrong field count at data row {number}")
            signals.append({name: row[name] for name in COLUMNS})
    return signals


def call_matlab(request: Path, response: Path) -> None:
    matlab = shutil.which("matlab")
    if matlab is None:
        raise ValueError("BackendError: MATLAB executable was not found on PATH")
    # 入出力パスは子プロセスの環境で渡し、MATLAB コードには展開しない。
    environment = dict(
        os.environ,
        SNS_TOOL_DIR=str(TOOL_DIR),
        SNS_REQUEST=str(request),
        SNS_RESPONSE=str(response),
    )
    expression = "addpath(getenv('SNS_TOOL_DIR')); importSignals(getenv('SNS_REQUEST'),getenv('SNS_RESPONSE'))"
    try:
        subprocess.run(
            [matlab, "-batch", expression],
            env=environment, timeout=120, check=True, capture_output=True,
        )
    except subprocess.SubprocessError as exc:
        raise ValueError("BackendError: MATLAB command failed or timed out") from exc


def run(config: Config) -> int:
    signals = read_signals(config.input, config.max_rows)
    with tempfile.TemporaryDirectory() as work:
        request = Path(work, "request.json")
        response = Path(work, "response.json")
        request.write_text(json.dumps({"signals": signals}, ensure_ascii=False), encoding="utf-8")
        backend = import_signals if config.backend == "stub" else call_matlab
        backend(request, response)
        result = json.loads(response.read_text(encoding="utf-8"))
        if (not isinstance(result, dict) or type(result.get("count")) is not int
                or result["count"] != len(signals) or result.get("signals") != signals):
            raise ValueError("BackendError: response does not match the import contract")

    config.output.parent.mkdir(parents=True, exist_ok=True)
    # 同じディレクトリに書き終えたファイルを、閉じてから一度で置換する。
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=config.output.parent, mode="w", encoding="utf-8", delete=False,
        ) as destination:
            temporary = Path(destination.name)
            json.dump(result, destination, ensure_ascii=False, indent=2)
            destination.write("\n")
        temporary.replace(config.output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(f"count={len(signals)} backend={config.backend}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="信号定義 CSV の変換サンプル")
    parser.add_argument("--config", type=Path, default=TOOL_DIR / "config.ini")
    args = parser.parse_args()
    try:
        return run(load_config(args.config))
    except (OSError, ValueError, csv.Error) as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
