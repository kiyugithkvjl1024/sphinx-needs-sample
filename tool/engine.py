"""GUI からモデル生成を実行し、処理経過を JSON Lines に残す。"""

import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import NamedTemporaryFile

if __package__:
    from .matlab_stub import build_model
else:
    from matlab_stub import build_model


DEFAULT_STUB = Path(__file__).with_name("matlab_stub.py").resolve()
EXPRESSION = re.compile(r"([0-9]{1,4})([+*/-])([0-9]{1,4})")


class GenerationError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def parse_expression(text: str) -> tuple[int, str, int]:
    match = EXPRESSION.fullmatch(text)
    if not match:
        raise GenerationError("InvalidExpression")
    left, op, right = match.groups()
    if op == "/" and int(right) == 0:
        raise GenerationError("DivisionByZero")
    return int(left), op, int(right)


def _paths_alias(path: Path, log: Path) -> bool:
    return path.resolve() == log.resolve() or (
        path.exists() and log.exists() and path.samefile(log)
    )


def _output_path(value: str) -> Path:
    try:
        path = Path(value)
        if not path.is_absolute() or path.suffix.lower() != ".json":
            raise GenerationError("InvalidPath")
        path = path.resolve()
        if not path.parent.is_dir() or path.exists() and not path.is_file():
            raise GenerationError("InvalidPath")
    except (OSError, RuntimeError, ValueError) as error:
        raise GenerationError("InvalidPath") from error
    return path


def _write_event(log, event, **details):
    try:
        log.write(json.dumps({"event": event, **details}, ensure_ascii=False) + "\n")
        log.flush()
    except (OSError, UnicodeError) as error:
        raise GenerationError("LogError") from error


def _run_stub(request, expected, stub, timeout, log):
    try:
        process = subprocess.Popen(
            [sys.executable, str(stub)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except OSError as error:
        raise GenerationError("StubError") from error

    try:
        _write_event(log, "start", pid=process.pid)
        try:
            response, _ = process.communicate(json.dumps(request).encode("utf-8"), timeout=timeout)
        except subprocess.TimeoutExpired as error:
            raise GenerationError("Timeout") from error
        except OSError as error:
            raise GenerationError("StubError") from error

        if process.returncode != 0:
            raise GenerationError("StubError")
        try:
            model = json.loads(response.decode("utf-8"))
        except (ValueError, RecursionError) as error:
            raise GenerationError("StubError") from error
        # JSON の数値の型と配列の順序も、モデルの契約と照合する。
        if json.dumps(model, sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise GenerationError("StubError")
        _write_event(log, "generated")
    finally:
        with process:
            if process.poll() is None:
                process.kill()
            process.wait()
        _write_event(log, "close", pid=process.pid)

    return model


def _save_model(path, model):
    temporary = None
    try:
        # 置換先と同じフォルダで書き終えてから、最終パスへ移す。
        with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(model, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        temporary.replace(path)
    except OSError as error:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass  # 元の保存エラーを伝える。
        raise GenerationError("SaveError") from error


def generate(expression: str, output: str, log: Path, *, stub=DEFAULT_STUB, timeout=10) -> dict:
    """スタブから得たモデルを、スタブの終了を確認してから保存する。"""
    log = Path(log)
    # パスが競合するときは、ログも開かずにモデルを保護する。
    try:
        if _paths_alias(Path(output), log):
            raise GenerationError("InvalidPath")
    except (OSError, RuntimeError, ValueError):
        pass  # パスの不備は以下で各エラーとして記録する。
    try:
        if log.exists() and not log.is_file():
            raise GenerationError("LogError")
        with log.open("a", encoding="utf-8") as journal:
            try:
                left, op, right = parse_expression(expression)
                path = _output_path(output)
                request = {"left": left, "operator": op, "right": right}
                model = _run_stub(request, build_model(left, op, right), stub, timeout, journal)
                _save_model(path, model)
                _write_event(journal, "saved", path=str(path))
                return model
            except GenerationError as error:
                if error.code != "LogError":
                    _write_event(journal, "error", code=error.code)
                raise
    except (OSError, ValueError) as error:
        raise GenerationError("LogError") from error
