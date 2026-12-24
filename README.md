# 信号定義 CSV 取込ツールと Sphinx-Needs テスト仕様

**Python だけで信号定義 CSV を JSON に変換できます。** Windows の起動バッチ、Python 本体、INI 設定、MATLAB 連携用のスタブを含むサンプルです。架空の信号3件を同梱しました。仕様とテスト結果は MyST で管理します。

[仕様の未網羅を探す](docs/coverage.md) ｜ [要求から実装・テスト項目まで](docs/spec.md) ｜ [実行結果](docs/results.md)

**要求をテストしていても、個別の仕様が抜けることがあります。** この例では、取込コマンドの契約と、異常終了後の再実行を別の仕様にしました。どちらに外部テスト項目があるかを、要求の網羅とは独立に確認できます。

## まず動かす

Python 3.11 以上を用意し、clone したフォルダの直下で実行します。題材ツールとその単体・外部テストには pip インストールも MATLAB も不要です。

**Windows のコマンドプロンプト**

```bat
tool\run.bat
type tool\output\signals.json
```

バッチは `py -3` を優先し、ランチャーがなければ `python` を使います。エクスプローラーからのダブルクリックでも、入力と出力は設定ファイルを基準に決まります。

**Linux・macOS またはバッチを使わない場合**

```sh
python3 tool/main.py
cat tool/output/signals.json
```

成功すると `count=3 backend=stub` が表示されます。出力の `count` は 3、`signals` の先頭は `{"Name": "DemoSpeed", "DataType": "double", "Unit": "m/s"}` です。**正常時は出力ファイルを全件置き換えます。** 既定の `tool/output/` は Git 管理外です。

### 入力とバックエンドを変える

[config.ini](tool/config.ini) をコピーし、`[import]` の設定を変更します。例えば `tool/my.ini` を用意したら `python tool/main.py --config tool/my.ini` または `tool\run.bat --config tool\my.ini` で起動します。空白のあるパスは二重引用符で囲みます。

| 設定 | 既定値 | 意味 |
| --- | --- | --- |
| `input` | `signals.csv` | [見本](tool/signals.csv)と同じ UTF-8 の CSV。BOM 可。必須列は Name、DataType、Unit |
| `output` | `output/signals.json` | 入力・設定とは別の出力先。相対パスはいずれも INI の場所が基準 |
| `max_rows` | `1000` | ヘッダーを除く上限。1〜1,000 の整数 |
| `backend` | `stub` | Python スタブを使う。`matlab` を指定すると MATLAB 版を起動 |

設定不備は `ConfigError`、必須列欠落は `CsvMissingColumn`、上限超過は `CsvRowLimitExceeded` を標準エラーへ出し、終了コード 1 で既存出力を保持します。

[Python スタブ](tool/matlab_stub.py)の `import_signals(request_path, response_path)` と [MATLAB 関数](tool/importSignals.m)の `importSignals(requestPath, responsePath)` は、要求ファイルの `{"signals": [...]}` を受け取り、応答ファイルに `{"count": N, "signals": [...]}` を書きます。信号が1件でも配列のままです。Python 本体はその応答を照合してから保存します。

`backend=matlab` には PATH 上の `matlab` と `-batch` 対応の MATLAB が必要です。見つからない場合は `BackendError` で停止します。同梱の .m も入出力を再現するスタブです。実際の Simulink データディクショナリ（.sldd）は変更しません。

## 全体図

**単体テスト仕様・外部テスト仕様は、それぞれテスト観点とテスト項目を内包します。** 各項目は同じテスト仕様の観点1件と、本流の検証対象1件以上にリンクします。実行結果は仕様の外に記録します。

```text
要求 REQ_CSV_IMP
 ├─ 仕様 SP_CSV     → 設計 DS_CSV  → 実装 IMP_BATCH / IMP_INI / IMP_MATLAB
 ├─ 仕様 SP_RECOVER → 設計 DS_SAVE → 実装 IMP_PY
 ├─ 単体テスト仕様 UT_IMPORT
 │   ├─ 観点3件（CSV・設定・スタブ）
 │   └─ 項目5件 ← 単体テスト結果5件
 └─ 外部テスト仕様 TS_IMPORT
     ├─ 観点4件（境界・異常応答・復帰・バッチ起動）
     └─ 項目6件 ← 外部テスト結果6件

実行経路  run.bat → main.py ← config.ini + CSV
                       └→ 要求JSON → 選択したスタブ → 応答JSON → 出力
```

## 仕様の未網羅を見つける

ビルドした「トレーサビリティと網羅性」の先頭に、外部テスト項目がない仕様が並びます。監査は次の3つを独立して集計します。

| 確認対象 | 分母 | 充足する直接リンク | 同梱例 |
| --- | --- | --- | --- |
| **仕様** | すべての仕様 | 外部テスト項目 → 仕様 | 2/2 |
| 要求 | すべての要求 | 外部テスト項目 → 要求 | 1/1 |
| 設計 | `design_test: required` の設計 | 単体または外部テスト項目 → 設計 | 1/1 |

[再実行の項目](docs/spec.md)は、同じ確認で要求と復帰仕様の両方を検証します。

```text
TC_RECOVER（外部テスト項目）
  ├─ checks   → TS_IMPORT（外部テスト仕様）
  ├─ covers   → TV_STATE（状態遷移の観点）
  └─ verifies → REQ_CSV_IMP, SP_RECOVER（要求と復帰仕様）
```

`checks` と `covers` が同じテスト仕様に属し、`verifies` の全対象がその要求の本流にある項目を数えます。テスト仕様の `targets`、単体テストから仕様へのリンク、親子関係を経由した間接リンクでは、外部テストの網羅を満たせません。**直接リンクがそろっても、試験の合格は別に判定します。**

### 設計レベルのテストを使う場面

ブラックボックステストだけで起動元、INI の配置、相対パス、設定値の型を組み合わせると、外部から試すパターンが増えます。そこで、外部テストでは利用者が観測できる入出力を確認し、内部の判断を切り分けたい箇所だけを設計レベルで追加検証します。仕様ごとの外部テストは引き続き必要です。

- **設定解決 `DS_CSV` は `required`**。単体テスト項目 `TC_INI` で `load_config` を直接呼び、INI 基準のパス解決と整数への変換を確認します。
- **出力更新 `DS_SAVE` は `optional`**。異常終了時の出力保持と復帰時の全置換を `TC_RECOVER` で外から観測できるため、設計への直接リンクがなくても不足に数えません。

全設計に `design_test` で要否、`test_reason` で判断の根拠を記録します。設計と実装の対応付けは要否にかかわらず必要です。

## テストを実行し、結果を取り込む

以降の `python` は使用する Python 3.11 以上のコマンドに読み替えます。

```sh
python -m unittest discover -s tests -p test_tool.py -v
```

上のコマンドはファイルを更新せずに [単体・外部テスト](tests/test_tool.py) を実行します。次のコマンドでは同じテストを実行し直し、[結果原稿](docs/results.md) と [採用する実行条件](docs/run_scope.json) を**今回の記録で置き換えます**。履歴が必要なら先に旧版を保存してください。

```sh
python tests/record_results.py
python tests/record_results.py --check
```

[取込処理](tests/record_results.py)はテスト名の `TC_...` を項目 ID に対応付け、unittest の成功・失敗・エラー・スキップをそれぞれ `passed`、`failed`、`error`、`skipped` として記録します。`--check` はテストを再実行せず、記録したツール版・仕様版と現在のファイル内容を照合します。

| 同梱の Linux 実行記録 | 結果 | 実行した経路 |
| --- | --- | --- |
| 単体テスト | 5件合格 | Python の CSV 検証、INI、Python スタブ |
| 外部テスト | 5件合格 | 別プロセスで Python を直接起動し、999・1,000・1,001行、必須列欠落、復帰を確認 |
| Windows バッチ固有のテスト | 1件未実施 | `TC_BATCH` は Windows でのみ引数と正常・異常の終了コードを検証 |

Windows で再実行すると外部テストは実際の `run.bat` を経由します。MATLAB 本体と .m の実行はこの自動テストに含めていません。

## 仕様書をビルドして監査する

ドキュメントのビルドには [requirements.txt](requirements.txt) で固定した Sphinx 8.2.3、Sphinx-Needs 6.3.0、MyST-Parser 4.0.1 を使います。Windows のコマンドプロンプトでは先頭の2行を `py -3.11 -m venv .venv`、`.venv\Scripts\activate.bat` に置き換えます。

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tests/record_results.py --check
sphinx-build -E -a -W -b html docs _build/html
sphinx-build -E -a -W -b needs docs _build/needs
python docs/audit_cases.py _build/needs/needs.json --portable
```

各コマンドが成功してから次へ進みます。ビルド失敗時に古い JSON を監査しないでください。`_build/html/index.html` を開くと、要求から実装ファイル、テスト観点、項目、結果までたどれます。出力は10型・40件です。

- **Python 経路の監査**　`--portable` は非 Windows の実行記録で `TC_BATCH` に明示されたスキップだけを対象外にします。結果の欠落・版違い・重複・失敗や他の項目のスキップはエラーです。同梱の記録では終了コード 0 です。
- **全件監査**　`python docs/audit_cases.py _build/needs/needs.json` を実行します。同梱の記録では `TC_BATCH` 未実施のため終了コード 1 です。HTML でも `TS_IMPORT` と `REQ_CSV_IMP` の未完を表示します。Windows で全件を実行・記録し、再ビルドして全項目が合格すれば終了コード 0 になります。
- **監査自体のテスト**　`python -m unittest discover -s tests -p test_audit.py -v` で一時コピーの原稿を変更し、欠落や誤リンクが抽出表と CLI に出ることを確かめます。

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
| 同項目の検証対象 | `test` | `verifies` → 同じ要求の本流にある要求・仕様・設計・実装（複数可） | `verifies_back` |
| 単体テスト結果 | `unit_result` | `records` → 単体のテスト項目 | `records_back` |
| 外部テスト結果 | `external_result` | `records` → 外部のテスト項目 | `records_back` |

例えば `ER_ROWS_1000` から `records` で `TC_ROWS_1000` に戻れます。項目の `checks` は外部テスト仕様 `TS_IMPORT`、`covers` は境界値観点 `TV_LIMIT`、`verifies` は入出力の仕様 `SP_CSV` を指します。逆リンクは Sphinx-Needs が生成します。

## 観点カタログ、適用表、完了の定義

[audit_cases.py](docs/audit_cases.py) の `VIEWS` は観点の語彙、`METHODS` は設計技法、`PLAN` は要求ごとの必須観点と予定項目、`IMPLEMENTATIONS` は設計ごとの実装一覧です。[適用表と抽出表](docs/coverage.md)で予定と実績を比較します。予定は要求レビューで決め、項目を削っても予定が消えないようにします。

- **設計完了**　要求から実装までの本流と予定の4構成要素がそろい、各要求に単体・外部のテスト仕様が各1件あります。必須観点と予定項目に過不足・重複がなく、全仕様・全要求に外部テスト項目が、テスト必須の全設計に単体または外部テスト項目が直接リンクしています。観点の十分性と期待値の妥当性は人がレビューします。
- **実行完了・合格**　ツール版、仕様版、環境、実行回が一致する正しい種別の結果が各項目に1件ずつあり、すべて合格し、証跡も確認できた時点です。Python 経路の合格だけでは Windows バッチを確認したことにはなりません。

### 監査で欠落を再現する

以下の欠落は個別の抽出表と CLI で区別できます。`python -m unittest discover -s tests -v` でそれぞれを再現できます。

| 一時コピーでの操作 | 検出される不備 | 対象 ID |
| --- | --- | --- |
| `TC_RECOVER` の `verifies` に要求だけ残す | 仕様が未網羅（仕様1/2、要求1/1） | `SP_RECOVER` |
| 同じ項目に復帰仕様だけ残す | 要求が未網羅（仕様2/2、要求0/1） | `REQ_CSV_IMP` |
| `TC_INI` の `verifies` に実装だけ残す | 要テスト設計に項目がない | `DS_CSV` |
| `DS_SAVE` を `optional` から `required` に変更 | 新たに必須となった設計だけが不足 | `DS_SAVE` |
| 復帰の項目 `TC_RECOVER` と結果 `ER_RECOVER` を削除 | 観点があるのに項目がない | `TV_STATE` |
| 単体の項目 `TC_COL_VALID` の `:covers:` 行を削除 | 項目が観点に属していない | `TC_COL_VALID` |
| 復帰の観点 `TV_STATE` とその項目・結果を削除 | 仕様に必須観点 `state` がない | `TS_IMPORT` |

`covers` や `verifies` の未設定は抽出表を生成できるように監査でエラーにします。他のテスト仕様の観点や複数の観点を指す項目も、予定の充足に数えません。

## ファイル構成と取り込み方

```text
tool/                  run.bat、main.py、config.ini、signals.csv、両スタブ
docs/
├── conf.py            型、リンク、必須欄、親の制約
├── index.md           目次と完了条件
├── spec.md            要求・仕様・設計・実装、テスト仕様・観点・項目
├── results.md         単体・外部テストの実行結果（自動生成）
├── run_scope.json     採用する実行条件（自動生成）
├── coverage.md        適用表と needtable の抽出例
├── _templates/case.need  テスト項目の本文テンプレート
└── audit_cases.py      観点カタログ、適用表、HTML・CLI 共通の監査
tests/                 test_tool.py、record_results.py、test_audit.py
deploy/                再公開スクリプトと systemd ユニット
reference/             先行調査時点の REPORT.md と要約版 index.html
```

1. 新規なら `docs/`、`tool/`、`tests/`、`requirements.txt` をコピーします。既存プロジェクトでは [conf.py](docs/conf.py) の型・リンク・スキーマを既存設定に統合し、目次に `spec`、`results`、`coverage` を追加します。
2. 仕様を個別に検証できる単位で分け、外部テスト項目の `verifies` に直接検証する仕様と要求を記載します。各設計の要否と根拠、本流と実ファイルのリンク、`IMPLEMENTATIONS`、`PLAN`、表示用の適用表を更新します。同じ要求・種別に複数のテスト仕様を置く場合は、適用表と監査の集計キーに仕様 ID を加えます。
3. 自分のテスト項目と実行コードを対応付け、取込処理の版計算対象、監査の実行範囲、再現テストを合わせます。結果を再取得してからビルドと監査を実行します。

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
sh deploy/publish.sh --portable
```

[公開スクリプト](deploy/publish.sh)は新しい `release.*` ディレクトリに HTML と `needs.json` を生成します。上の例は Python 経路を対象にします。全件合格を要求するときは `--portable` を外します。記録の版照合、警告なしのビルド、指定した監査がすべて成功したときだけ `current` を差し替えます。再起動や Serve の再設定は不要です。通常の `_build/html` を更新しても配信中の版は変わりません。

配信には Sphinx が出力するツールのダウンロード用ファイル（`_downloads/`）、原稿のコピー（`_sources/`）、 `needs.json` も含まれます。自分の資料へ置き換える際は公開範囲を確認してください。旧版と失敗時の作業ディレクトリは残るので、整理する際は `readlink -f ~/.local/share/sphinx-needs-sample/current` で使用中の版を確認します。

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
