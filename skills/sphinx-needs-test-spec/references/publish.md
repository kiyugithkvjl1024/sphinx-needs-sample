# 文書の常設配信

端末を再起動しても同じ URL で読めるようにする手順である。例は Linux の systemd ユーザーサービスと Tailscale Serve を使い、配信名を `sample-docs` とする。

## 1. 先に決めること

| 決めること | 決め方 |
|---|---|
| 配信名 | 文書ごとに1つ。作った版は `~/.local/share/配信名/` に残る |
| 内側のポート | ループバックだけで待ち受ける番号。`ss -ltn` に出ていない番号を選ぶ |
| 外側のポート | 閲覧者が開く HTTPS の番号。`tailscale serve status` に出ていない番号を選ぶ |
| 読める人 | Serve は tailnet の中だけに出る。インターネットへ出る Funnel は、依頼されたときだけ使う |
| 公開する中身 | 次の表で決める |

内側と外側のポートは、配信中のほかの文書と共用しない。共用すると、片方の更新や停止でもう片方が消える。

| HTML と一緒に出るもの | 中身 | 出すかどうか | 出さない方法 |
|---|---|---|---|
| `_sources/`、`needs.json` | 画面に出ないコメントや隠した need も含む、原稿の全文 | 出さない | `deploy/publish.py` の `EXCLUDED` に最初から入れてある |
| `_downloads/` | 実装対応表から開ける、実装と設定ファイルのソース | 読める人の全員にソースを見せてよいときだけ出す | `{download}` をファイル名だけの文字に直す |
| 報告書の表紙 | 実行環境の文字列 | 端末名と利用者名は出さない | `tests/conftest.py` の `ENVIRONMENT` に書かない |

## 2. 初回の設置

最初の版を作る。

```sh
python deploy/publish.py sample-docs
```

`~/.config/systemd/user/sample-docs.service` を作る。

```ini
[Unit]
Description=sample-docs

[Service]
ExecStart=/usr/bin/python3 -m http.server 18380 --bind 127.0.0.1 --directory %h/.local/share/sample-docs/current
Restart=on-failure

[Install]
WantedBy=default.target
```

サービスを起動し、外側のポートへつなぐ。ログアウト中も配信するには、`loginctl show-user "$USER" -p Linger` が `Linger=yes` であることも要る。

```sh
systemctl --user daemon-reload
systemctl --user enable --now sample-docs.service
tailscale serve --bg --https=8450 http://127.0.0.1:18380
tailscale serve status
```

3章のコマンドを流し、外側の URL から読めることを確かめる。

## 3. 更新

```sh
python deploy/publish.py sample-docs https://端末名.tailnet名.ts.net:8450/
```

1. 新しいフォルダでビルドし、監査する。警告か指摘があれば止まり、配信中の版は変わらない。
2. `current` を新しい版に付け替える。サービスの再起動は要らない。
3. 全ファイルを URL から取得し直し、作った HTML と比べる。別の文書のポートを指している、中継が古い内容を返す、といった間違いはここで分かる。

作業中の `_build/html` は配信に使わない。

## 4. 戻す・止める

前の版は `~/.local/share/sample-docs/release.*/html` に残る。`ls -dt` で新しい順に並べて選び、付け替える。古い版を消すときは、`readlink -f ~/.local/share/sample-docs/current` が指す版を残す。

```sh
ln -sfn ~/.local/share/sample-docs/release.XXXXXXXX/html ~/.local/share/sample-docs/current
```

止めるのは、この文書のポートとサービスだけにする。`tailscale serve reset` は、ほかの配信も消すので使わない。

```sh
tailscale serve --https=8450 off
systemctl --user disable --now sample-docs.service
```
