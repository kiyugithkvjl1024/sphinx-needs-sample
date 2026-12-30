"""監査に合格した HTML だけを、配信中の版と入れ替える。

python deploy/publish.py 配信名 [公開 URL]

公開 URL を書くと、入れ替えた後に全ファイルを取得し、作った HTML と同じかを照合する。
"""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
# 公開しないもの。原稿のコピーとビルドの記録で、どのページからも使わない。
# 実装のソースは {download} から開けるので残る。公開しないときは、{download} をファイル名の文字に直す。
EXCLUDED = ["_sources", "needs.json", ".buildinfo"]


def run(*command):
    if subprocess.run([sys.executable, *command], cwd=ROOT).returncode:
        raise SystemExit("公開しない。配信中の版は変えていない")


def compare(url, html):
    """公開 URL から全ファイルを取得し、作った HTML と比べる。"""
    files = sorted(path for path in html.rglob("*") if path.is_file())
    for path in files:
        address = f"{url.rstrip('/')}/{quote(path.relative_to(html).as_posix())}"
        try:
            with urlopen(address, timeout=30) as response:
                same = response.read() == path.read_bytes()
        except URLError as error:
            raise SystemExit(f"取得できない {address} {error}") from None
        if not same:
            raise SystemExit(f"作った HTML と違う内容が配信されている {address}")
    print(f"配信内容が作った HTML と一致 {len(files)}件")


def main():
    base = Path.home() / ".local/share" / sys.argv[1]
    base.mkdir(parents=True, exist_ok=True)
    release = Path(tempfile.mkdtemp(prefix="release.", dir=base))
    html = release / "html"
    run("-m", "sphinx", "-E", "-a", "-W", "-q", "-b", "html", "-d", release / "doctrees", "docs", html)
    run("docs/audit.py", html / "needs.json")
    for path in (html / name for name in EXCLUDED):
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink(missing_ok=True)
    # 同じフォルダの中で名前を付け替えるので、入れ替えの途中は配信されない。前の版は戻せるように残す。
    (release / "current").symlink_to(html)
    os.replace(release / "current", base / "current")
    print(f"配信中の版 {html}")
    if len(sys.argv) > 2:
        compare(sys.argv[2], html)


if __name__ == "__main__":
    main()
