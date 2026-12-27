# 四則演算モデル生成ツールのテスト仕様サンプル

Windows の電卓風 GUI と、その要求・仕様・設計・実装からテスト結果までを追跡する MyST + Sphinx-Needs のサンプルである。たとえば「減算のときだけ左右の配線が逆になる」という不具合を、どの仕様とどの項目で検出できるかをたどれる。ツールも自動テストも MATLAB なしで動く。

- [ツールを動かす](#ツールを動かす)
- [テスト仕様書をビルドする](#テスト仕様書をビルドする)
- [仕様と結果をたどる](#仕様と結果をたどる)
- [テストを実行して結果を取り込む](#テストを実行して結果を取り込む)
- [自分のプロジェクトに取り込む](#自分のプロジェクトに取り込む)

## ツールを動かす

Python 3.11 以降と Tcl/Tk、デスクトップ画面を用意する。ツールは標準ライブラリだけを使う。Windows では `py -3 -m tkinter` でテストウィンドウが開くことを確認し、閉じてから [tool/run.bat](tool/run.bat) をダブルクリックする。リポジトリ直下から次のコマンドでも起動できる。

```sh
python tool/main.py
```

1. 電卓で **1 → 2 → × → 3** を押す。式には `12*3` と表示される。「削除」は末尾の1文字、C は式全体を消す。
2. 「参照…」から保存先を選ぶか、既定の `tool/output/model.json` を使う。**既存のファイルは生成成功時に置き換わる。** 試すときは新しい名前を指定する。
3. **モデルを生成** を押す。「生成完了」と表示されたら、右側のプレビューと保存された JSON の両方を確認する。

```text
Constant A (12) ──→ 端子1 ┐
                           Multiply ──→ Outport Y
Constant B ( 3) ──→ 端子2 ┘
```

入力は半角数字1〜4桁の整数2個と、加減乗除いずれか1個である。演算結果を計算して1個の定数にまとめると、どの演算を選んだか、どの端子につないだかが消える。そこで、ブロック4個の種類・座標と配線3本をモデルとして残す。除数がゼロのときはスタブを起動せず、既存のモデルを保護する。

### 設定・ログ・スタブの境界

[config.ini](tool/config.ini) の `[model]` に初期出力先 `output` とログ先 `log` を指定する。相対指定は INI のあるフォルダを基準に解決する。別の設定を使う場合は `python tool/main.py --config my.ini` で起動する。独自の保存先では親フォルダを用意し、画面に直接入力するパスには絶対パスと拡張子 `.json` を使う。モデルとログは別ファイルにする。

[engine.py](tool/engine.py) が生成ごとに [matlab_stub.py](tool/matlab_stub.py) を別プロセスで起動する。標準入力に `{"left":12,"operator":"*","right":3}` を渡すと、標準出力に `blocks` と `lines` を含む JSON が返る。応答を照合し、終了を確認してから、出力先と同じフォルダで書き終えた一時ファイルを指定先へ移す。応答期限は10秒である。タイムアウト時はプロセスを強制終了して回収する。

既定のログは `tool/output/generation.jsonl` である。1行1イベントで追記し、成功時は `start → generated → close → saved` の順になる。起動と終了は PID、保存はパス、失敗は `error` の理由コードから追える。

このスタブは MATLAB の起動から終了までとモデルの構造を、Python だけで再現するためのものである。生成物は Simulink で開く `.slx` ではない。実機に移す場合の差し替え箇所は `engine._run_stub` である。MATLAB 連携処理で同じ要求を受けてモデルを作り、終了を保証し、検証用の構造を返すようにする。実機への切り替え機能は含めていない。

## テスト仕様書をビルドする

リポジトリ直下で実行する。確認環境は Python 3.11、Sphinx 8.2.3、Sphinx-Needs 6.3.0、MyST-Parser 4.0.1、Read the Docs テーマ 3.0.2 である。

```sh
python -m venv .venv
```

Windows のコマンドプロンプトでは `.venv\Scripts\activate.bat`、Linux では `. .venv/bin/activate` で有効化する。

```sh
python -m pip install -r requirements.txt
python tests/record_results.py --check
python -m sphinx -E -a -W -b html docs _build/html
python -m sphinx -E -a -W -b needs docs _build/needs
python docs/check_tables.py _build/html
python docs/audit_cases.py _build/needs/needs.json
```

`_build/html/index.html` をブラウザで開く。同梱の実行記録を使ってビルドできるので、読むだけなら GUI の起動は不要である。`--check` はツール版・仕様版の照合だけを行う。Sphinx は警告、表の照合と監査は不備を検出すると終了コードが非ゼロになる。

## 仕様と結果をたどる

「トレーサビリティと網羅性」の集計で、実行結果と直接リンク網羅を確認する。マトリックスでは要求・仕様ごとに設計・実装、テスト項目、実行結果をたどる。たとえば加算の仕様 `SP_ADD` の行から E2-01 の条件と期待値を開ける。

```text
要求 ─→ 仕様 ─→ 設計 ─→ 実装
 │       │       │
 │       │       └── 必要な設計だけを単体・外部テスト項目で検証
 └───────┴────────── 要求と仕様の両方を外部テスト項目で検証

機能ごとのテスト仕様 ＝ 観点グループ（節）＋ テスト項目
  単体テスト仕様 ─→ 節 ─→ テスト項目 ←─ 単体テスト結果
  外部テスト仕様 ─→ 節 ─→ テスト項目 ←─ 外部テスト結果
```

[要求・仕様・設計・実装](docs/spec.md)は、一つずつ合否を判断できる32仕様に分けた。要求単位の集計だけでは、加算を確認して除算を忘れたときに気づけない。

| 要求 | 仕様数と主な内容 | 単体テスト仕様 | 外部テスト仕様 |
|---|---|---|---|
| 入力 | 9件。数字・演算子、削除・クリア、保存先の決定・取消、構文・桁数・ゼロ除算 | [U1 式の解析](docs/features/parse.md) 8件 | [E1 画面入力](docs/features/input.md) 20件 |
| モデル | 8件。演算別の4ブロック種、定数、端子接続、座標、プレビュー | [U2 ブロックの構築](docs/features/blocks.md) 4件 | [E2 モデル生成](docs/features/model.md) 5件 |
| 実行 | 15件。起動・多重起動防止・終了、保存・置換・完了表示、パス3条件、異常応答・期限・保護、ログ3条件 | [U3 異常応答](docs/features/engine.md) 6件 | [E3 起動・終了と出力](docs/features/run.md) 10件 |

本流では子から親に `specifies`、`designs`、`implements` を張り、Sphinx-Needs が逆リンクを生成する。1つの設計が同じ要求の複数仕様を実現できる。テスト仕様は `targets` で要求へ、節は `in_spec` でテスト仕様へ、項目は `checks` と `covers` でテスト仕様と節へつなぐ。

- 項目の `verifies` で検証対象を直接指定する。要求と仕様は外部テスト項目のリンクを別々に数える。
- ブラックボックスで桁数や先頭ゼロを総当たりすると、操作の組み合わせが膨らむ。式の解析と、端子順・座標を厳密に調べるモデル構築に絞って設計を直接検証する。`design_test: required` と根拠 `test_reason` のある2設計が分母である。画面と実行制御は `optional` である。
- 結果は仕様とは別に保存し、`records` で項目へリンクする。対象版・仕様版・環境・実行回が一致する結果を1項目につき1件だけ採用する。

### 星取り表と項目表の読み方

**1節につき観点表1枚と、その直下に項目表1枚**を置く。画面幅によらず6つのテスト仕様の全16節で同じ構成である。星取り表の行は観点と値、列は項目 No. であり、○ はその項目で確認する値を示す。補足には注意点と省略理由を記載する。

たとえば E1 の式の編集は数字入力、演算キー、1字削除、全消去の4節に分ける。演算キーの節では `+`、`-`、`*`、`÷` の担当項目を確認できる。1字削除の節では、削除前の表示と削除回数を同じ列で縦に読む。E1-17 は「複数文字」と「2回」の両方に ○ が付き、操作列 `8+2⌫⌫` と期待する式表示 `8` は項目表にある。

星取り表の No. から直下の項目表の行に移動する。項目表には項目ごとに変わる入力・条件と期待値を並べ、共通の条件や観測点は表の下に記載する。全消去のように全項目で期待値が等しい節では「共通の期待値・条件」にまとめる。U1 で項目ごとに異なる解析結果は「戻り値／例外」の1列で示す。自動テストでは左辺・演算子・右辺・例外を個別に照合し、他の節でも表で省略した観測点を含むすべての期待値を用いる。

[共通設定](docs/index.md#共通設定)の式は `8+2`、既存モデルと既存ログはなしである。項目表の「—」は共通設定と同じ値を示す。E2-04 は演算だけを除算に変え、E2-05 はさらに右辺を1に変える。除算では最小の正の除数を確認し、他の3演算では右辺2で種類を判別できるため右辺1を省略する。

[計画](docs/matrix.py) の `PLAN` は要求別の適用表と節ごとの必須の組み合わせを定める。[観点の分類](docs/viewpoints.py)はキー列や入力式から、表示の文字数や境界値などの区分を求める。数字・演算キーは種類別、削除・クリアは操作前の表示と回数の組み合わせで数える。全節の候補62通りのうち、必須は53通り、理由付き省略は9通りである。両表は同じ[テスト項目](docs/items.md)から生成する。星取り表には計画した観点値を表示するため、項目がなくても行が残る。必須の抜け、重複、未分類、[省略理由](docs/rationale.py)の欠落を監査で検出する。

## テストを実行して結果を取り込む

GUI を表示できる環境で実行する。各テストの出力先は一時フォルダである。

```sh
python -m unittest discover -s tests -v
python tests/record_results.py
```

1行目は監査や表の回帰テストも含み、記録済みの原稿を更新しない。2行目は題材の53項目（単体18項目、外部35項目）を実行し、[結果](docs/results.md)と[採用する実行条件](docs/run_scope.json)を上書きする。再度ビルドして監査する。過去の記録は Git で参照できる。

Linux の画面のない環境では Tk と Xvfb があれば、それぞれのコマンドに `xvfb-run -a` を付けて実画面と同じウィジェットを操作できる。画面を用意できず未実施になった項目は合格に数えない。外部テストは Tk のボタンを操作し、子プロセス、保存内容、表示、ログを検査する。ファイル選択ダイアログの戻り値はテストで与える。Windows のバッチ、OS のダイアログそのもの、実 MATLAB はこの53項目の対象外である。

### 抜けを再現する

```sh
python -m unittest discover -s tests -p test_audit.py -v
```

原稿の一時コピーや読み込んだデータだけを書き換える。たとえば `TC_ADD` から `SP_ADD` へのリンクを外すと要求3/3のまま仕様31/32となり、監査が失敗する。減算の項目を削ると必須の組み合わせの不足、右辺1の省略理由を消すと理由未記入を検出する。こうした異常を検出できれば回帰テストは合格である。

本流・適用表・組み合わせに不足がなく、観測点と省略理由のレビューを終えた時点で設計完了となる。実行完了には、さらに対象の全項目の合格が必要である。文章の妥当性や未定義の仕様そのものは、リンクの監査だけでは判定できない。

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

1. `requirements.txt`、`docs/`、`tests/` をコピーし、[conf.py](docs/conf.py) の型とスキーマを確認する。題材の `tool/` とダウンロード先を実際の実装へ置き換える。
2. 仕様を検証可能な単位に分け、設計の要否と根拠を決める。[監査](docs/audit_cases.py)の `IMPLEMENTATIONS`、[網羅性ページ](docs/coverage.md)のマトリックスも自分の ID に合わせる。
3. `matrix.py`、`viewpoints.py`、`rationale.py`、`case_defaults.py` で観点、必須と省略、共通値を決め、機能別の原稿と項目を用意する。両表の列と [HTML 照合](docs/check_tables.py)を合わせる。
4. [項目ドライバー](tests/test_tool.py)と [GUI 操作](tests/gui_driver.py)で、観点値から操作を決め、実測値を `exp_*` ごとに返す。項目 ID がテスト名になり、期待値の不足・余分・不一致を検出する。[記録処理](tests/record_results.py)の版算出対象も変更する。
5. 自分の題材で欠落を検出する回帰テストを用意し、実測結果を取り込んでからビルドと監査を実行する。

## Tailscale での常設配信（任意）

Linux の配信端末で systemd と Tailscale を使う例である。ローカルビルドだけならこの節は不要である。

公開 URL は `https://<配信端末のMagicDNS名>:8446/` である。実際の URL は配信端末で `tailscale serve status` を実行して確認する。スマートフォンなどの閲覧端末も同じ tailnet に接続し、TCP 8446 番への接続が許可されていることを確認する。

```text
tailnet の端末
  → Tailscale Serve（HTTPS 8446、Funnel 無効）
  → 127.0.0.1:18376（systemd ユーザーサービス）
  → ~/.local/share/sphinx-needs-sample/current/（監査済みの HTML 一式）
```

[配信サービス](deploy/sphinx-needs-sample.service)はループバックだけで待ち受ける。再起動後の配信には `tailscaled` とユーザーサービスの自動起動が必要である。ログアウト中も配信する場合は `loginctl show-user "$USER" -p Linger` で `Linger=yes` を確認する。[Tailscale Serve の永続設定](https://tailscale.com/docs/reference/tailscale-cli/serve#effects-of-rebooting-and-restarting)には `--bg` を使う。

### 再ビルドと再公開

配信端末でリポジトリ直下から実行する。初回は上記の手順で `.venv` を用意する。

```sh
sh deploy/publish.sh
```

[公開スクリプト](deploy/publish.sh)は新しい `release.*` ディレクトリに HTML と `needs.json` を生成する。未実施も含め、合格していない項目があると公開を止める。記録の版照合、警告なしのビルド、指定した監査、配信する HTML の観点表と項目表の照合がすべて成功したときだけ `current` を差し替える。再起動や Serve の再設定は不要である。通常の `_build/html` を更新しても配信中の版は変わらない。

配信には Sphinx が出力するツールのダウンロード用ファイル（`_downloads/`）、原稿のコピー（`_sources/`）、`needs.json` も含まれる。自身の資料に置き換える際は公開範囲を確認する。旧版と失敗時の作業ディレクトリは残るので、整理する際は `readlink -f ~/.local/share/sphinx-needs-sample/current` で使用中の版を確認する。

### 停止

`tailscale serve status` で 8446 番の転送先が `127.0.0.1:18376` であることを確認し、この配信だけを止める。他の配信も消える `serve reset` は使わない。

```sh
tailscale serve --bg --https=8446 http://127.0.0.1:18376 off &&
systemctl --user disable --now sphinx-needs-sample.service
tailscale serve status
```

### 停止後の再開・初回設置

初回設置時だけ、公開スクリプトを実行してから次の2行で systemd ユニットを登録する。既に登録済みの場合は省略する。

```sh
install -Dm 0644 deploy/sphinx-needs-sample.service ~/.config/systemd/user/sphinx-needs-sample.service
systemctl --user daemon-reload
```

`tailscale serve status` と `ss -ltn` で 8446 番と 18376 番が他の用途に使われていないことを確認してから再開する。

```sh
systemctl --user enable --now sphinx-needs-sample.service &&
tailscale serve --bg --https=8446 http://127.0.0.1:18376
systemctl --user is-active sphinx-needs-sample.service
tailscale serve status
```

表示された 8446 番の URL を開き、ページのタイトルが「四則演算モデル生成ツールのテスト仕様」であることを確認する。
