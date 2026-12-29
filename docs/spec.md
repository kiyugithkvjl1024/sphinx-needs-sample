---
orphan: true
---

# 四則演算モデル生成ツールの要求・仕様・設計・実装

本書は、四則演算モデル生成ツールの要求・仕様・設計・実装を定義する正式な仕様書である。テスト仕様書とは独立した文書として単独で通して読める構成としている。

## 対象システムの概要

四則演算モデル生成ツールは、電卓形式の GUI から四則演算の式と出力先パスを指定して **モデルを生成** を実行することで、Python 製 MATLAB スタブ（別プロセス）により定数・演算・出力の各ブロックと配線を組み立て、スタブの終了を確認した後に模擬モデル（JSON）を保存し、画面にプレビューを描画するツールである。

- **入力**: 0〜9999 の整数2個（先頭ゼロを含め各4桁以内）と四則演算子（`+`、`-`、`*`、`/`）1個からなる式、および保存先の絶対パス（拡張子 `.json`）
- **出力**: MATLAB なしで検査可能な JSON 形式のブロック図モデルと、実行経過を記録する別ファイルのログ
- **動作条件**: ログ用フォルダは書き込み可能とし、スタブの標準応答期限は 10 秒とする

## 本書の構成と読み方

本書は機能領域ごとの3章で構成し、各章の中で **要求（`REQ_*`）→ 仕様（`SP_*`）→ 設計（`DS_*`）→ 実装（`IMP_*`）** の順に定義する。

| 章 | 対象要求 | 扱う範囲 |
|---|---|---|
| {ref}`spec-input` | {need}`REQ_INPUT <REQ_INPUT>` | 電卓画面での式入力・編集・保存先選択と、入力式の分解・検証 |
| {ref}`spec-model` | {need}`REQ_MODEL <REQ_MODEL>` | 四則演算ブロック・定数・配線・配置の構築と画面プレビュー |
| {ref}`spec-run` | {need}`REQ_RUN <REQ_RUN>` | スタブの別プロセス起動・重複防止・終了確認・JSON 保存・異常時保護・ログ記録 |

- **仕様の粒度**: 1つの仕様 ID（`SP_*`）に、合否を個別に判定できる振る舞いを1つ記載する。
- **設計とテスト方針**: 各設計（`DS_*`）の `design_test` は、設計単位の単体テストを必須とするか（`required`）、外部テストでの確認を主とするか（`optional`）を示す。
- **テスト仕様との対応**: 各要求・仕様・設計・実装カード内の「検証するテスト項目」から、別文書である {doc}`index` 側のテスト項目へ直接辿れる。

### 優先度（`priority`）の基準

`priority` は、その仕様が満たされないときの影響で決める。以下の基準を 2026-12-29 に正式採用した。

```{table}
:class: coverage-table priority-list

| 優先度 | 基準 |
|---|---|
| 高（high） | 既存のデータを失う、または誤ったモデルを正しい結果として保存する |
| 中（medium） | 不正な入力や異常を適切に扱えない、保存先を取り違える、処理の経過を追えない |
| 低（low） | 画面の表示や編集操作の誤りで、利用者がその場で気づいてやり直せる |
```

## 関連文書（別文書）

| 役割 | 文書 | 内容 |
|---|---|---|
| テスト仕様書 | {doc}`index` | 本書の要求・仕様・設計・実装を検証する機能別テスト仕様とテスト項目一覧（{doc}`items`） |
| 確認・監査用の参照文書 | {doc}`coverage` | トレーサビリティと網羅性の判定、省略・対象外の記録（{doc}`omissions`）、各種調査資料 |
| 影響範囲の探索 | {doc}`explore` | 1件の要求・仕様・設計・実装を起点とした上流・下流の追跡 |
| テスト実行記録 | {doc}`results` | テスト項目を実行した判定・実行回・環境・版 |

(spec-input)=
## 電卓画面で式と保存先を指定し、誤入力を修正できる

```{req} 電卓画面で式と保存先を指定し、誤入力を修正できる
:id: REQ_INPUT

入力範囲は0〜9999の整数2個。先頭ゼロを含めた入力桁数は各4桁以内とする。
```

```{spec} 数字キーを押すと、押した数字が式の末尾に加わる
:id: SP_DIGIT
:priority: low
:specifies: REQ_INPUT
```

```{spec} 四則演算キーは式に対応する半角記号（+、-、*、/）を追加する
:id: SP_OPERATOR
:priority: low
:specifies: REQ_INPUT
```

```{spec} 1字削除で式の末尾だけを取り除く
:id: SP_BACK
:priority: low
:specifies: REQ_INPUT
```

```{spec} クリアで式全体を空にする
:id: SP_CLEAR
:priority: low
:specifies: REQ_INPUT
```

```{spec} 参照で確定したファイルのパスが出力先欄に入る
:id: SP_PICK
:priority: medium
:specifies: REQ_INPUT
```

```{spec} 参照をキャンセルすると元のパスを維持する
:id: SP_CANCEL
:priority: medium
:specifies: REQ_INPUT
```

```{design} 入力欄と保存ダイアログ
:id: DS_FORM
:designs: SP_DIGIT, SP_OPERATOR, SP_BACK, SP_CLEAR, SP_PICK, SP_CANCEL
:design_test: optional
:test_reason: キー操作の結果を画面で確認できる。

式と保存先を別の文字列として保持し、参照ダイアログが空文字列を返したときは保存先を更新しない。
```

```{impl} 電卓画面と生成操作
:id: IMP_GUI
:implements: DS_FORM

{download}`tool/main.py <../tool/main.py>`　画面の構築、入力・参照、生成中の操作制御、プレビュー。
```

```{impl} Windows 起動ランチャー
:id: IMP_BAT
:implements: DS_FORM

{download}`tool/run.bat <../tool/run.bat>`　スクリプトの配置先を基準に GUI を起動する。
```

```{impl} 既定の出力先とログ
:id: IMP_INI
:implements: DS_FORM

{download}`tool/config.ini <../tool/config.ini>`　相対パスは INI のあるフォルダを基準に解決する。
```

```{spec} 2つの整数と演算子1個の形でない式は起動前に InvalidExpression で拒否する
:id: SP_SYNTAX
:priority: medium
:specifies: REQ_INPUT
```

```{spec} 片方でも5桁以上なら起動前に InvalidExpression で拒否する
:id: SP_LIMIT
:priority: medium
:specifies: REQ_INPUT
```

```{spec} 除数が0なら起動前に DivisionByZero で拒否する
:id: SP_ZERO
:priority: medium
:specifies: REQ_INPUT
```

```{design} 式の分解と検証
:id: DS_PARSE
:designs: SP_SYNTAX, SP_LIMIT, SP_ZERO
:design_test: required
:test_reason: 両辺の桁・記号・先頭ゼロを画面で総当たりせず、解析関数で境界を切り分ける。

式全体を ASCII 数字1〜4桁、演算子1個、ASCII 数字1〜4桁の順で照合する。両辺を十進整数に変換してから除数を検査する。
```

```{impl} 入力式の解析
:id: IMP_PARSE
:implements: DS_PARSE

{download}`tool/engine.py <../tool/engine.py>`　parse_expression が左右の値と演算子を返す。
```

(spec-model)=
## 入力した四則演算をブロック図として保存・確認できる

```{req} 入力した四則演算をブロック図として保存・確認できる
:id: REQ_MODEL

出力は MATLAB なしで検査できる JSON 形式の模擬モデルとする。
```

```{spec} 加算なら OP に Add を置く
:id: SP_ADD
:priority: high
:specifies: REQ_MODEL
```

```{spec} 減算なら OP に Subtract を置く
:id: SP_SUB
:priority: high
:specifies: REQ_MODEL
```

```{spec} 乗算なら OP に Multiply を置く
:id: SP_MUL
:priority: high
:specifies: REQ_MODEL
```

```{spec} 除算なら OP に Divide を置く
:id: SP_DIV
:priority: high
:specifies: REQ_MODEL
```

```{spec} 左右の入力値をそれぞれ定数ブロック A、B に設定する
:id: SP_CONSTANT
:priority: high
:specifies: REQ_MODEL
```

```{spec} A を OP の端子1、B を端子2、OP の出力を Outport の Y に接続する
:id: SP_WIRE
:priority: high
:specifies: REQ_MODEL
```

```{spec} A、B、OP、Y の位置を順に (40,40)、(40,140)、(200,90)、(360,90) とする
:id: SP_LAYOUT
:priority: low
:specifies: REQ_MODEL
```

```{spec} 保存成功後、生成した演算ブロックを画面に表示する
:id: SP_PREVIEW
:priority: low
:specifies: REQ_MODEL
```

```{design} 定数2個と演算・出力ブロックの配置
:id: DS_MODEL
:designs: SP_ADD, SP_SUB, SP_MUL, SP_DIV, SP_CONSTANT, SP_WIRE, SP_LAYOUT, SP_PREVIEW
:design_test: required
:test_reason: 画面上で重なる可能性がある端子順と座標は、モデル構築関数の戻り値で正確に判定する。

整数2個と演算子を受け取り、ブロックの配列 blocks と有向接続の配列 lines を持つ JSON を返す。式を数値に畳み込まず、減算や除算でも左辺から第1端子に接続する。
```

```{impl} MATLAB スタブ
:id: IMP_STUB
:implements: DS_MODEL

{download}`tool/matlab_stub.py <../tool/matlab_stub.py>`　build_model がブロックと接続を構築し、標準出力に JSON を返す。
```

(spec-run)=
## 生成を指示し、処理の終了と保存の成否を後から確認できる

```{req} 生成を指示し、処理の終了と保存の成否を後から確認できる
:id: REQ_RUN

出力先とログは別ファイルとし、ログ用フォルダは書き込み可能とする。標準の応答期限は10秒。
```

```{spec} 有効な式とパスで生成を押すと MATLAB スタブを別プロセスで1回起動する
:id: SP_START
:priority: medium
:specifies: REQ_RUN
```

```{spec} 処理中は生成ボタンを無効にして重複起動を防ぐ
:id: SP_BUSY
:priority: medium
:specifies: REQ_RUN

生成中は数字・演算・編集・参照を含む全ボタンと出力先パス欄を無効にする。画面を閉じずに処理を終えた場合は再び操作できる状態に戻す。
```

```{spec} 正常応答後は起動したプロセスの終了を確認してから保存する
:id: SP_CLOSE
:priority: medium
:specifies: REQ_RUN
```

```{spec} 指定した絶対パスにモデルを UTF-8 の JSON として保存する
:id: SP_SAVE
:priority: high
:specifies: REQ_RUN
```

```{spec} 保存に成功したら既存モデルを新しいモデルで全置換する
:id: SP_REPLACE
:priority: high
:specifies: REQ_RUN
```

```{spec} 保存成功後、画面に「生成完了」を表示する
:id: SP_COMPLETE
:priority: low
:specifies: REQ_RUN
```

```{spec} 相対パスを指定すると起動前に InvalidPath で拒否する
:id: SP_ABSOLUTE
:priority: medium
:specifies: REQ_RUN
```

```{spec} 拡張子が .json 以外なら起動前に InvalidPath で拒否する（大文字小文字は区別しない）
:id: SP_SUFFIX
:priority: medium
:specifies: REQ_RUN
```

```{spec} 親フォルダがない場合は起動前に InvalidPath で拒否する
:id: SP_FOLDER
:priority: medium
:specifies: REQ_RUN
```

```{spec} スタブの出力がモデルの契約と異なる場合は StubError を表示する
:id: SP_RESPONSE
:priority: high
:specifies: REQ_RUN
```

```{spec} 応答期限を超えたスタブを強制終了して回収する
:id: SP_TIMEOUT
:priority: medium
:specifies: REQ_RUN

画面に Timeout を表示し、応答期限を超えたことを通知する。
```

```{spec} スタブの異常時は既存モデルのバイト列を保持する
:id: SP_PRESERVE
:priority: high
:specifies: REQ_RUN
```

```{spec} 成功時のログに start、generated、close、saved の順で記録する
:id: SP_LOG
:priority: medium
:specifies: REQ_RUN
```

```{spec} 再生成時は前回までのログを残して末尾に追加する
:id: SP_APPEND
:priority: high
:specifies: REQ_RUN
```

```{spec} 失敗時はログの末尾に error と理由コードを記録する
:id: SP_ERROR_LOG
:priority: medium
:specifies: REQ_RUN

ログを開けない場合と、ログがモデルの出力先と同一ファイルの場合は記録しない。
```

```{spec} モデルの置換に失敗したときは既存のバイト列を保持し、SaveError を表示する
:id: SP_SAVE_ERROR
:priority: high
:specifies: REQ_RUN
```

```{spec} モデルとログが同一ファイルを指す場合は起動前に InvalidPath で拒否し、ファイルを変更しない
:id: SP_CONFLICT
:priority: high
:specifies: REQ_RUN
```

```{spec} スタブへの応答待ちには標準で10秒の期限を設定する
:id: SP_DEADLINE
:priority: medium
:specifies: REQ_RUN
```

```{spec} 生成中の終了要求には「生成処理の終了を待っています。」と表示し、処理完了後に画面を閉じる
:id: SP_WAIT_CLOSE
:priority: medium
:specifies: REQ_RUN
```

```{spec} INI で指定したモデルとログの相対パスは INI のあるフォルダを基準に解決する
:id: SP_INI
:priority: medium
:specifies: REQ_RUN
```

```{design} 生成ジョブの実行、終了待ちと保存
:id: DS_RUN
:designs: SP_START, SP_BUSY, SP_CLOSE, SP_SAVE, SP_REPLACE, SP_COMPLETE, SP_ABSOLUTE, SP_SUFFIX, SP_FOLDER, SP_RESPONSE, SP_TIMEOUT, SP_PRESERVE, SP_LOG, SP_APPEND, SP_ERROR_LOG, SP_SAVE_ERROR, SP_CONFLICT, SP_DEADLINE, SP_WAIT_CLOSE, SP_INI
:design_test: optional
:test_reason: 外部から画面、生成物、子プロセスとログを照合できる。

GUI のバックグラウンド処理がスタブに要求を送り、応答契約を照合する。子プロセスを回収した後、出力先と同じフォルダの一時ファイルを置換する。起動、応答確認、終了確認、保存結果を1行ずつ記録する。
```

```{impl} 生成と保存の制御
:id: IMP_ENGINE
:implements: DS_RUN

{download}`tool/engine.py <../tool/engine.py>`　generate がプロセスの起動・終了、ファイル保存、ログ出力を担当する。
```

```{impl} 起動設定の解決と画面の状態制御
:id: IMP_SESSION
:implements: DS_RUN

{download}`tool/main.py <../tool/main.py>`　load_config が {download}`INI <../tool/config.ini>` のパスを解決する。App が生成中の操作を制限し、終了要求を処理完了まで保留する。
```
