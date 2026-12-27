# モデル生成の要求・仕様・設計・実装

1つの仕様 ID に、合否を個別に判定できる振る舞いを1つ記載する。各仕様の「検証するテスト項目」から条件と期待値を確認できる。1件を起点とした上流・下流は {doc}`explore` で調べる。

`priority` は、その仕様が満たされないときの影響で決める。

```{table}
:class: coverage-table priority-list

| 優先度 | 基準 |
|---|---|
| 高（high） | 既存のデータを失う、または誤ったモデルを正しい結果として保存する |
| 中（medium） | 不正な入力や異常を適切に扱えない、保存先を取り違える、処理の経過を追えない |
| 低（low） | 画面の表示や編集操作の誤りで、利用者がその場で気づいてやり直せる |
```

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
```

```{design} 生成ジョブの実行、終了待ちと保存
:id: DS_RUN
:designs: SP_START, SP_BUSY, SP_CLOSE, SP_SAVE, SP_REPLACE, SP_COMPLETE, SP_ABSOLUTE, SP_SUFFIX, SP_FOLDER, SP_RESPONSE, SP_TIMEOUT, SP_PRESERVE, SP_LOG, SP_APPEND, SP_ERROR_LOG
:design_test: optional
:test_reason: 外部から画面、生成物、子プロセスとログを照合できる。

GUI のバックグラウンド処理がスタブに要求を送り、応答契約を照合する。子プロセスを回収した後、出力先と同じフォルダの一時ファイルを置換する。起動、応答確認、終了確認、保存結果を1行ずつ記録する。
```

```{impl} 生成と保存の制御
:id: IMP_ENGINE
:implements: DS_RUN

{download}`tool/engine.py <../tool/engine.py>`　generate がプロセスの起動・終了、ファイル保存、ログ出力を担当する。
```
