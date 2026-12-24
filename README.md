# MyST + Sphinx-Needs でつなぐ要求・実装・テスト

信号定義 CSV を Simulink データディクショナリ（`.sldd`）に取り込む架空の MATLAB 関数を題材に、**要求から実装までの本流**と、**単体・外部のテスト仕様から結果まで**を双方向にたどるサンプルです。ビルドと監査に MATLAB は不要です。

[要求から実装・テスト仕様までの原稿](docs/spec.md)と[模擬テスト結果](docs/results.md)は別ファイルです。[トレーサビリティと網羅性](docs/coverage.md)で両者を照合します。

## 全体図

**単体テスト仕様・外部テスト仕様は、それぞれテスト観点とテスト項目を内包します。** 観点は「何に着目するか」、項目は「どんな入力で何を確認するか」を表します。実行結果は仕様の外に記録し、テスト項目にリンクします。

```text
要求 REQ_CSV_IMP
 ├─→ 仕様 SP_CSV → 設計 DS_CSV → 実装 IMP_CSV
 │
 ├─ 単体テスト仕様 UT_COLUMNS
 │   ├─ テスト観点 1件（入力区分）
 │   └─ テスト項目 2件 ── 検証対象は設計 DS_CSV
 │
 └─ 外部テスト仕様 TS_IMPORT
     ├─ テスト観点 3件（境界値・異常応答・状態遷移）
     └─ テスト項目 5件 ── 検証対象は仕様 SP_CSV

仕様内    テスト項目 ── covers ──→ 同じテスト仕様内のテスト観点
別管理    単体テスト結果 2件 ── records ──→ 単体のテスト項目
          外部テスト結果 5件 ── records ──→ 外部のテスト項目
```

例えば、必須列の欠落を単体で確かめるときは列名の配列を渡して例外 ID を見ます。外部からは不正な CSV を渡し、例外 ID に加えて既存の5件が変更されないことまで確かめます。

## ビルドして監査する

Python 3.11（venv、pip を含む）で検証しています。[requirements.txt](requirements.txt) で Sphinx 8.2.3、Sphinx-Needs 6.3.0、MyST-Parser 4.0.1 を固定しています。clone したディレクトリの直下で実行します。

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
sphinx-build -E -a -W -b html docs _build/html &&
sphinx-build -E -a -W -b needs docs _build/needs &&
python docs/audit_cases.py _build/needs/needs.json
```

Windows のコマンドプロンプトでは最初の2行を `py -3.11 -m venv .venv`、`.venv\Scripts\activate.bat` に置き換え、最後の3行は `&&` でつないで1行で実行します。ビルドが失敗したら古い JSON を監査しないでください。結果ファイルだけを差し替えたときも `-E -a` で全ページを再評価します。`-W` はスキーマ違反などの警告をエラーにします。

1. `_build/html/index.html` を開き、「トレーサビリティと網羅性」の上流・下流リンクをたどります。本流、テスト仕様、テスト観点、テスト項目の対応表と適用表があり、続く不備の抽出表は該当なしなら `No needs passed the filters` と表示されます。
2. `_build/needs/needs.json` には10型・24件の need が出力されます。サンプルは**模擬結果7件**を含むため、初回から「本流・テスト仕様・テスト結果の監査 OK」（終了コード 0）になります。
3. 自動テストは `python -m unittest discover -s tests -v` で実行します。元の原稿を残したまま一時コピーを変更し、再ビルドして異常の検出を確かめます。

## Tailscale での常設配信（任意）

Linux の配信端末で systemd と Tailscale を使う例です。ローカルビルドだけならこの節は不要です。

公開 URL は `https://<配信端末のMagicDNS名>:8446/` です。実際の URL は配信端末で `tailscale serve status` を実行して確認します。スマートフォンなどの閲覧端末も同じ tailnet に接続し、TCP 8446 番への接続が許可されていることを確認してください。

```text
tailnet の端末
  → Tailscale Serve（HTTPS 8446、Funnel 無効）
  → 127.0.0.1:18376（systemd ユーザーサービス）
  → ~/.local/share/sphinx-needs-sample/current/（監査済みの HTML 一式）
```

[配信サービス](deploy/sphinx-needs-sample.service)はループバックだけで待ち受けます。再起動後の配信には `tailscaled` とユーザーサービスの自動起動が必要です。ログアウト中も配信する場合は `loginctl show-user "$USER" -p Linger` で `Linger=yes` を確認してください。[Tailscale Serve の永続設定](https://tailscale.com/docs/reference/tailscale-cli/serve#effects-of-rebooting-and-restarting)には `--bg` を使います。

### 再ビルドと再公開

配信端末でリポジトリ直下から実行します。初回は上記の手順で `.venv` を用意してください。

```sh
sh deploy/publish.sh
```

[公開スクリプト](deploy/publish.sh)は新しい `release.*` ディレクトリに HTML と `needs.json` を生成します。警告なしのビルドと監査に成功したときだけ `current` を差し替えます。再起動や Serve の再設定は不要です。通常の `_build/html` を更新しても配信中の版は変わりません。

配信には Sphinx が出力する原稿のコピー（`_sources/`）と `needs.json` も含まれます。自分の資料へ置き換える際は公開範囲を確認してください。旧版と失敗時の作業ディレクトリは残るので、整理する際は `readlink -f ~/.local/share/sphinx-needs-sample/current` で使用中の版を確認します。

### 停止

`tailscale serve status` で 8446 番の転送先が `127.0.0.1:18376` であることを確認し、この配信だけを止めます。他の配信も消える `serve reset` は使いません。

```sh
tailscale serve --bg --https=8446 http://127.0.0.1:18376 off &&
systemctl --user disable --now sphinx-needs-sample.service
tailscale serve status
```

### 停止後の再開・初回設置

初回設置時だけ、公開スクリプトを実行してから次の2行で unit を登録します。既に登録済みなら省略します。

```sh
install -Dm 0644 deploy/sphinx-needs-sample.service ~/.config/systemd/user/sphinx-needs-sample.service
systemctl --user daemon-reload
```

`tailscale serve status` と `ss -ltn` で 8446 番と 18376 番がほかの用途に使われていないことを確認してから再開します。

```sh
systemctl --user enable --now sphinx-needs-sample.service &&
tailscale serve --bg --https=8446 http://127.0.0.1:18376
systemctl --user is-active sphinx-needs-sample.service
tailscale serve status
```

表示された 8446 番の URL を開き、ページのタイトルが「Sphinx-Needs テスト仕様サンプル」であることを確認します。

## 型とリンク

| 項目 | need の型 | 子に記載するリンク | 親からの逆リンク |
| --- | --- | --- | --- |
| 要求 | `req` | 本流の起点 | — |
| 仕様 | `spec` | `specifies` → 要求 | `specifies_back` |
| 設計 | `design` | `designs` → 仕様 | `designs_back` |
| 実装 | `impl` | `implements` → 設計 | `implements_back` |
| 単体テスト仕様 | `unit_spec` | `targets` → 要求 | `targets_back` |
| 外部テスト仕様 | `external_spec` | `targets` → 要求 | `targets_back` |
| テスト観点 | `test_view` | `in_spec` → 所属テスト仕様 | `in_spec_back` |
| テスト項目 | `test` | `checks` → 所属テスト仕様 | `checks_back` |
| 同項目の観点 | `test` | `covers` → 同じ仕様内のテスト観点 | `covers_back` |
| 同項目の検証対象 | `test` | `verifies` → 要求・仕様・設計・実装のいずれか | `verifies_back` |
| 単体テスト結果 | `unit_result` | `records` → 単体のテスト項目 | `records_back` |
| 外部テスト結果 | `external_result` | `records` → 外部のテスト項目 | `records_back` |

本流の3種類のリンクは一覧用の `links` と `links_back` にも集めます。実装は架空の MATLAB 関数の実装単位を示す記録です。ソースコードの存在や動作は監査しません。

### 1,000行のテスト項目をたどる

[テスト項目 `TC_ROWS_1000`](docs/spec.md) には次のリンクを書きます。仕様側の観点一覧と項目一覧は Sphinx-Needs が逆リンクから生成します。

```text
:checks: TS_IMPORT
:covers: TV_LIMIT
:verifies: SP_CSV
```

- `checks` で外部テスト仕様、`covers` で境界値の観点、`verifies` で公開関数の仕様に直接移れます。`TV_LIMIT` の `in_spec` も `TS_IMPORT` を指します。
- 結果 `ER_ROWS_1000` からは `records` で項目に戻り、`checks` と `targets` をたどって要求 `REQ_CSV_IMP` に戻れます。
- 逆に `SP_CSV` の `verifies_back` からは、この仕様を直接検証する外部テスト項目5件を特定できます。

## 観点カタログと適用表

[audit_cases.py](docs/audit_cases.py) の `VIEWS` はテスト観点の語彙、`METHODS` はテスト設計技法です。要求レビュー時に必要な観点と予定項目を `PLAN` に確定します。予定をテスト項目一覧から逆算すると、テスト項目を消したときに予定まで消えてしまいます。

| 種別 | テスト観点と ID | 網羅項目 |
| --- | --- | --- |
| 単体 | 入力区分 `domain` · `TV_DOMAIN` | `valid` 必須3列あり、`missing_unit` Unit 列なし |
| 外部 | 境界値 `boundary` · `TV_LIMIT` | `before` 999行、`at` 1,000行、`after` 1,001行 |
| 外部 | 異常応答 `fault_response` · `TV_FAULT` | `missing_col` 必須列欠落時の既存データ保護 |
| 外部 | 状態遷移 `state` · `TV_STATE` | `recover` 同じセッションでエラー直後に再実行 |

テスト観点にカタログのキー `viewpoint` と技法 `technique` を、テスト項目に予定と照合するキー `item` を指定します。`:template: case` で前提・入力・手順・期待結果・合否基準から本文を生成します。

## 完了の定義

- **本流とテスト設計**　すべての要求に仕様、すべての仕様に設計、すべての設計に実装が必要です。要求IDと適用表が一致し、この例では各要求に単体・外部のテスト仕様を各1件置きます。各仕様に必須観点を1件ずつ置き、各予定項目にテスト項目を1件ずつ割り当てます。検証対象は同じ要求に属する本流上の1件です。観点の十分性や期待値は人がレビューします。
- **実行と合格**　各テスト項目に対応する種別の結果があり、ツール版 `tool_ver`、仕様版 `spec_rev`、環境 `env`、実行回 `run` が `SCOPE` と一致する結果がちょうど1件、かつ `verdict` が `passed` なら合格です。過去の実行回は合格に数えません。`failed` は不合格、`error` は実行エラー、`skipped` や対象結果なしは未確認です。実際の完了判断には実測値と証跡の確認が必要です。

### 監査で欠落を再現する

次の3つは個別の抽出表と CLI で区別できます。`python -m unittest discover -s tests -v` でそれぞれを再現できます。

| 一時コピーでの操作 | 検出される不備 | 対象 ID |
| --- | --- | --- |
| 復帰の項目 `TC_RECOVER` と結果 `ER_RECOVER` を削除 | 観点があるのに項目がない | `TV_STATE` |
| 単体の項目 `TC_COL_VALID` の `:covers:` 行を削除 | 項目が観点に属していない | `TC_COL_VALID` |
| 復帰の観点 `TV_STATE` とその項目・結果を削除 | 仕様に必須観点 `state` がない | `TS_IMPORT` |

`covers` の未設定は抽出表を生成できるように監査でエラーにします。他の仕様の観点や複数の観点を指す項目も、予定の充足に数えません。

例えば一時コピーの `docs/results.md` から `ER_ROWS_1000` のブロックを削って再ビルドすると、監査は終了コード 1 になり、次の3件が分かります。

```text
TC_ROWS_1000 結果なし
TS_IMPORT 未合格の項目あり
REQ_CSV_IMP 未完
```

[自動テスト](tests/test_audit.py)では、本流の各段階で途切れた枝、未計画の要求、テスト仕様のない要求、観点の誤所属や検証対象の取り違え、結果の欠落・不合格・種別違い・仕様版違い・スキップ・重複を検出します。抽出表に行が出てもビルド自体は成功し得るため、CI では必ず監査まで実行します。

## ファイル構成と取り込み方

```text
README.md
requirements.txt
.gitignore
docs/
├── conf.py               型、リンク、必須欄、列挙値、親の制約
├── index.md              目次と完了条件
├── spec.md               本流4型、単体・外部のテスト仕様・観点・項目
├── results.md            単体テスト結果と外部テスト結果（模擬）
├── coverage.md           適用表と needtable の抽出例
├── _templates/case.need  テスト項目の本文のテンプレート
└── audit_cases.py        観点カタログ、適用表、HTML・CLI 共通の監査
tests/
└── test_audit.py         正常系・異常系の再現テスト
deploy/
├── publish.sh            ビルド、監査、公開版の切り替え
└── sphinx-needs-sample.service  ローカル配信用の systemd ユニット
reference/                先行調査の REPORT.md と要約版 index.html
```

1. 新規なら `docs/` と `requirements.txt` をコピーします。既存の Sphinx へは [conf.py](docs/conf.py) の拡張、型、リンク、スキーマ、テンプレート設定を既存定義に統合し、目次へ `spec`、`results`、`coverage` を追加します。自前の `links` を使う場合は本流の一覧に混ざらないよう調整します。
2. 自分の本流を記入し、`PLAN` と表示用の適用表を更新してテスト仕様・観点・項目を置き換えます。全 `req` が監査対象です。同じ要求・種別に複数のテスト仕様を置く場合は、適用表と監査の集計キーにテスト仕様 ID を加えます。
3. **模擬結果を取り除き**、実行計画から `SCOPE` を更新します。実際の結果は実行ごとに固有の ID で `results.md` に記録します。仕様変更時は基準版を進めます。実行結果のない項目が監査で未確認となるのは正常です。
4. ビルドと監査を再実行します。テストも移す場合はサンプル固有の ID と期待値を変更します。`.venv/` と `_build/` は Git の対象外です。

[先行調査の第5節](reference/REPORT.md#example)と[要約版](reference/index.html)は背景資料です。このサンプルでは結果も need として管理し、監査はビルドした `needs.json` のみを読みます。別途 `run.json` を渡す必要はありません。
