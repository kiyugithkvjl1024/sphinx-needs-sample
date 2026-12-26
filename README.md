# 四則演算モデル生成ツールのテスト仕様サンプル

Windows の電卓風 GUI と、その要求・仕様・設計・実装からテスト結果までを追跡する MyST + Sphinx-Needs のサンプルです。たとえば「減算のときだけ左右の配線が逆になる」という不具合を、どの仕様とどの項目で検出できるかをたどれます。ツールも自動テストも MATLAB なしで動きます。

- [ツールを動かす](#ツールを動かす)
- [テスト仕様書をビルドする](#テスト仕様書をビルドする)
- [仕様と結果をたどる](#仕様と結果をたどる)
- [テストを実行して結果を取り込む](#テストを実行して結果を取り込む)
- [自分のプロジェクトに取り込む](#自分のプロジェクトに取り込む)

## ツールを動かす

Python 3.11 以降と Tcl/Tk、デスクトップ画面を用意します。ツールは標準ライブラリだけを使います。Windows では `py -3 -m tkinter` でテストウィンドウが開くことを確認し、閉じてから [tool/run.bat](tool/run.bat) をダブルクリックします。リポジトリ直下から次のコマンドでも起動できます。

```sh
python tool/main.py
```

1. 電卓で **1 → 2 → × → 3** を押します。式には `12*3` と表示されます。「削除」は末尾の1文字、C は式全体を消します。
2. 「参照…」から保存先を選ぶか、既定の `tool/output/model.json` を使います。**既存のファイルは生成成功時に置き換わります。** 試すときは新しい名前を指定してください。
3. **モデルを生成** を押します。「生成完了」と表示されたら、右側のプレビューと保存された JSON の両方を確認します。

```text
Constant A (12) ──→ 端子1 ┐
                           Multiply ──→ Outport Y
Constant B ( 3) ──→ 端子2 ┘
```

入力は半角数字1〜4桁の整数2個と、加減乗除いずれか1個です。演算結果を計算して1個の定数にまとめると、どの演算を選んだか、どの端子につないだかが消えます。そこで、ブロック4個の種類・座標と配線3本をモデルとして残します。除数がゼロのときはスタブを起動せず、既存のモデルを保護します。

### 設定・ログ・スタブの境界

[config.ini](tool/config.ini) の `[model]` に初期出力先 `output` とログ先 `log` を指定します。相対指定は INI のあるフォルダを基準に解決します。別の設定を使う場合は `python tool/main.py --config my.ini` で起動します。独自の保存先では親フォルダを用意し、画面に直接入力するパスには絶対パスと拡張子 `.json` を使います。モデルとログは別ファイルにしてください。

[engine.py](tool/engine.py) が生成ごとに [matlab_stub.py](tool/matlab_stub.py) を別プロセスで起動します。標準入力に `{"left":12,"operator":"*","right":3}` を渡すと、標準出力に `blocks` と `lines` を含む JSON が返ります。応答を照合し、終了を確認してから、出力先と同じフォルダで書き終えた一時ファイルを指定先へ移します。応答期限は10秒です。タイムアウト時はプロセスを強制終了して回収します。

既定のログは `tool/output/generation.jsonl` です。1行1イベントで追記し、成功時は `start → generated → close → saved` の順になります。起動と終了は PID、保存はパス、失敗は `error` の理由コードから追えます。

このスタブは MATLAB の起動から終了までとモデルの構造を、Python だけで再現するためのものです。生成物は Simulink で開く `.slx` ではありません。実機に移す場合の差し替え箇所は `engine._run_stub` です。MATLAB 連携処理で同じ要求を受けてモデルを作り、終了を保証し、検証用の構造を返すようにします。実機への切り替え機能は含めていません。

## テスト仕様書をビルドする

リポジトリ直下で実行します。確認環境は Python 3.11、Sphinx 8.2.3、Sphinx-Needs 6.3.0、MyST-Parser 4.0.1、Read the Docs テーマ 3.0.2 です。

```sh
python -m venv .venv
```

Windows のコマンドプロンプトでは `.venv\Scripts\activate.bat`、Linux では `. .venv/bin/activate` で有効化します。

```sh
python -m pip install -r requirements.txt
python tests/record_results.py --check
python -m sphinx -E -a -W -b html docs _build/html
python -m sphinx -E -a -W -b needs docs _build/needs
python docs/check_tables.py _build/html
python docs/audit_cases.py _build/needs/needs.json
```

`_build/html/index.html` をブラウザで開きます。同梱の実行記録を使ってビルドできるので、読むだけなら GUI の起動は不要です。`--check` はツール版・仕様版の照合だけを行います。Sphinx は警告、表の照合と監査は不備を検出すると終了コードが非ゼロになります。

## 仕様と結果をたどる

最初に「トレーサビリティと網羅性」を開きます。上段では実行の合否と、直接リンクを持つ対象の割合を分けて示します。追跡例から `SP_ADD`、E2-01 の条件・期待値、実行結果の順に開けます。対応する実装は仕様の「対応設計」からたどれます。

```text
要求 ─→ 仕様 ─→ 設計 ─→ 実装
 │       │       │
 │       │       └── 必要な設計だけを単体・外部テスト項目で検証
 └───────┴────────── 要求と仕様の両方を外部テスト項目で検証

機能ごとのテスト仕様 ＝ 観点グループ（節）＋ テスト項目
  単体テスト仕様 ─→ 節 ─→ テスト項目 ←─ 単体テスト結果
  外部テスト仕様 ─→ 節 ─→ テスト項目 ←─ 外部テスト結果
```

[要求・仕様・設計・実装](docs/spec.md)は、一つずつ合否を判断できる32仕様に分けています。要求単位の集計だけでは、加算を確認して除算を忘れたときに気づけません。

| 要求 | 仕様数と主な内容 | 単体テスト仕様 | 外部テスト仕様 |
|---|---|---|---|
| 入力 | 9件。数字・演算子、削除・クリア、保存先の決定・取消、構文・桁数・ゼロ除算 | [U1 式の解析](docs/features/parse.md) 8件 | [E1 画面入力](docs/features/input.md) 9件 |
| モデル | 8件。演算別の4ブロック種、定数、端子接続、座標、プレビュー | [U2 ブロックの構築](docs/features/blocks.md) 4件 | [E2 モデル生成](docs/features/model.md) 5件 |
| 実行 | 15件。起動・多重起動防止・終了、保存・置換・完了表示、パス3条件、異常応答・期限・保護、ログ3条件 | [U3 異常応答](docs/features/engine.md) 6件 | [E3 起動・終了と出力](docs/features/run.md) 10件 |

本流では子から親に `specifies`、`designs`、`implements` を張り、Sphinx-Needs が逆リンクを生成します。1つの設計が同じ要求の複数仕様を実現できます。テスト仕様は `targets` で要求へ、節は `in_spec` でテスト仕様へ、項目は `checks` と `covers` でテスト仕様と節へつなぎます。

- 項目の `verifies` で検証対象を直接指定します。要求と仕様は外部テスト項目のリンクを別々に数えます。
- ブラックボックスで桁数や先頭ゼロを総当たりすると、操作の組み合わせが膨らみます。式の解析と、端子順・座標を厳密に調べるモデル構築に絞って設計を直接検証します。`design_test: required` と根拠 `test_reason` のある2設計が分母です。画面と実行制御は `optional` です。
- 結果は仕様とは別に保存し、`records` で項目へリンクします。対象版・仕様版・環境・実行回が一致する結果を1項目につき1件だけ採用します。

### 星取り表と項目表の読み方

各節のテスト目的・内容と選定理由を読んだら、星取り表の行で観点と値、列で項目 No.、○ で選択を確認します。右端の「補足」に注意点と省略理由を示します。No. を押すと直下の項目表の該当行に移動します。入力と期待値は2段見出しで分け、期待値は演算ブロック、定数、接続、座標、画面表示などを個別に照合します。

[共通設定](docs/index.md)は `8+2`、モデル・ログとも既存なしです。項目表の「—」は変更なしです。E2-04 は演算だけを除算に、E2-05 はさらに右辺を1にします。除算には最小の正の除数を追加し、他の3演算は右辺2で種類を判別できるため右辺1を省略します。

[計画](docs/matrix.py) の `AXES` が値のカタログ、`PLAN` が要求別の適用表と節ごとの必須の組み合わせです。両表は同じ[テスト項目](docs/items.md)を抽出します。星取り表の行は計画から作るので、項目が消えても空行が残ります。節内の選択肢の直積47通りのうち、必須42通りと[理由付きの省略](docs/rationale.py)5通りを区別します。必須の抜け、重複、未分類、理由のない省略は監査で検出します。

## テストを実行して結果を取り込む

GUI を表示できる環境で実行します。各テストの出力先は一時フォルダです。

```sh
python -m unittest discover -s tests -v
python tests/record_results.py
```

1行目は監査や表の回帰テストも含み、記録済みの原稿を更新しません。2行目は題材の42項目を実行し、[結果](docs/results.md)と[採用する実行条件](docs/run_scope.json)を上書きします。再度ビルドして監査してください。過去の記録は Git で参照できます。

Linux の画面のない環境では Tk と Xvfb があれば、それぞれのコマンドに `xvfb-run -a` を付けて実画面と同じウィジェットを操作できます。画面を用意できず未実施になった項目は合格に数えません。外部テストは Tk のボタンを操作し、子プロセス、保存内容、表示、ログを検査します。ファイル選択ダイアログの戻り値はテストで与えます。Windows のバッチ、OS のダイアログそのもの、実 MATLAB はこの42項目の対象外です。

### 抜けを再現する

```sh
python -m unittest discover -s tests -p test_audit.py -v
```

原稿の一時コピーや読み込んだデータだけを書き換えます。たとえば `TC_ADD` から `SP_ADD` へのリンクを外すと要求3/3のまま仕様31/32となり、監査が失敗します。減算の項目を削ると必須の組み合わせの不足、右辺1の省略理由を消すと理由未記入を検出します。こうした異常を検出できれば回帰テストは合格です。

設計完了の条件は、本流・適用表・組み合わせに不足がなく、観測点と省略理由をレビュー済みであることです。実行完了には、さらに対象の全項目の合格が必要です。文章の妥当性や未定義の仕様そのものは、リンクの監査だけでは判定できません。

## 自分のプロジェクトに取り込む

```text
tool/         GUI、Windows ランチャー、INI、生成処理、MATLAB スタブ
docs/         入口、仕様、項目、結果、網羅性ページ、型・スキーマと監査
  features/   機能ごとの単体テスト仕様・外部テスト仕様
  _templates/ 項目の詳細表示に使う case.need
  _static/    Read the Docs テーマ用の表・網羅性のスタイル
tests/        自動テスト、GUI の操作、結果取り込み、監査と表の回帰テスト
deploy/       任意の常設配信
reference/    移行前の調査資料。ビルドと監査の対象外
```

1. `requirements.txt`、`docs/`、`tests/` をコピーし、[conf.py](docs/conf.py) の型とスキーマを確認します。題材の `tool/` とダウンロード先を実際の実装へ置き換えます。
2. 仕様を検証可能な単位に分け、設計の要否と根拠を決めます。[監査](docs/audit_cases.py)の `IMPLEMENTATIONS`、[網羅性ページ](docs/coverage.md)と[追跡例](docs/coverage_overview.py)も自分の ID に合わせます。
3. `matrix.py`、`rationale.py`、`case_defaults.py` で観点、必須と省略、共通値を決め、機能別の原稿と項目を用意します。両表の列と [HTML 照合](docs/check_tables.py)を合わせます。
4. [項目ドライバー](tests/test_tool.py)と [GUI 操作](tests/gui_driver.py)で、観点値から操作を決め、実測値を `exp_*` ごとに返します。項目 ID がテスト名になり、期待値の不足・余分・不一致を検出します。[記録処理](tests/record_results.py)の版算出対象も変更します。
5. 自分の題材で欠落を検出する回帰テストを用意し、実測結果を取り込んでからビルドと監査を実行します。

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

[公開スクリプト](deploy/publish.sh)は新しい `release.*` ディレクトリに HTML と `needs.json` を生成します。未実施も含め、合格していない項目があると公開を止めます。記録の版照合、警告なしのビルド、指定した監査、配信する HTML の観点表と項目表の照合がすべて成功したときだけ `current` を差し替えます。再起動や Serve の再設定は不要です。通常の `_build/html` を更新しても配信中の版は変わりません。

配信には Sphinx が出力するツールのダウンロード用ファイル（`_downloads/`）、原稿のコピー（`_sources/`）、`needs.json` も含まれます。自身の資料に置き換える際は公開範囲を確認してください。旧版と失敗時の作業ディレクトリは残るので、整理する際は `readlink -f ~/.local/share/sphinx-needs-sample/current` で使用中の版を確認します。

### 停止

`tailscale serve status` で 8446 番の転送先が `127.0.0.1:18376` であることを確認し、この配信だけを止めます。他の配信も消える `serve reset` は使いません。

```sh
tailscale serve --bg --https=8446 http://127.0.0.1:18376 off &&
systemctl --user disable --now sphinx-needs-sample.service
tailscale serve status
```

### 停止後の再開・初回設置

初回設置時だけ、公開スクリプトを実行してから次の2行で systemd ユニットを登録します。既に登録済みの場合は省略します。

```sh
install -Dm 0644 deploy/sphinx-needs-sample.service ~/.config/systemd/user/sphinx-needs-sample.service
systemctl --user daemon-reload
```

`tailscale serve status` と `ss -ltn` で 8446 番と 18376 番が他の用途に使われていないことを確認してから再開します。

```sh
systemctl --user enable --now sphinx-needs-sample.service &&
tailscale serve --bg --https=8446 http://127.0.0.1:18376
systemctl --user is-active sphinx-needs-sample.service
tailscale serve status
```

表示された 8446 番の URL を開き、ページのタイトルが「四則演算モデル生成ツールのテスト仕様」であることを確認します。
