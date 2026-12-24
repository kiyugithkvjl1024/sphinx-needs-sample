#!/bin/sh
# 配信端末で実行。配信中の版はビルドと監査が終わるまで変更しない。
set -eu
cd "$(dirname "$0")/.."
umask 077
base="$HOME/.local/share/sphinx-needs-sample"
mkdir -p "$base"
release=$(mktemp -d "$base/release.XXXXXXXX")

.venv/bin/sphinx-build -E -a -W -b html -d "$release/doctrees" docs "$release/html"
.venv/bin/python docs/audit_cases.py "$release/html/needs.json"
test -s "$release/html/index.html"
if [ -n "$(find "$release/html" -type l -print -quit)" ]; then
    echo "公開先にシンボリックリンクを含められません" >&2
    exit 1
fi

# 同一ファイルシステム内でリンクを切り替える。旧版は復旧用に残す。
ln -s "$release/html" "$release/next"
mv -Tf "$release/next" "$base/current"
printf '配信ディレクトリを更新しました %s\n' "$release/html"
