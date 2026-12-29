# テスト項目の詳細

::::{dropdown} 表記と関連文書を開く（全57件のテスト項目詳細）

全57件のテスト項目の詳細（前提・入力・手順・期待値・合否判定基準）を機能別に記載する。各節を開いて項目一覧を表示し、さらに個別の項目を開いて詳細を確認できる。

:::{dropdown} 共通表記と上流文書への参照

「—」は {ref}`共通設定 <common-settings>` からの追加変更なしを示す。略記の意味は {ref}`期待値の表記 <expected-notation>` に示す。各項目が検証する上流文書は、要求仕様書（{doc}`requirements`）・仕様書（{doc}`spec`）・設計書（{doc}`design`）・実装対応表（{doc}`implementation`）を参照する。

:::

::::

## U1　式の解析

::::{dropdown} U1 のテスト項目一覧を開く（8件：U1-01〜U1-08）

:::{dropdown} U1-01（TC_MIN）｜最小の整数

```{test} 最小の整数
:id: TC_MIN
:checks: UT_PARSE
:covers: TV_LIMIT
:case_no: U1-01
:formula: 0+0
:verifies: DS_PARSE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 式を parse_expression に渡し、戻り値の3要素タプルまたは例外コードを記録する。
:exp_left: 0
:exp_symbol: +
:exp_right: 0
:exp_error: なし
:criterion: 戻り値と例外有無が期待値と一致すること。
```

:::

:::{dropdown} U1-02（TC_MAX）｜両辺が上限

```{test} 両辺が上限
:id: TC_MAX
:checks: UT_PARSE
:covers: TV_LIMIT
:case_no: U1-02
:formula: 9999-9999
:verifies: DS_PARSE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 式を parse_expression に渡し、戻り値の3要素タプルまたは例外コードを記録する。
:exp_left: 9999
:exp_symbol: -
:exp_right: 9999
:exp_error: なし
:criterion: 戻り値と例外有無が期待値と一致すること。
```

:::

:::{dropdown} U1-03（TC_PAD）｜先頭ゼロを十進数で解釈

```{test} 先頭ゼロを十進数で解釈
:id: TC_PAD
:checks: UT_PARSE
:covers: TV_ZERO
:case_no: U1-03
:formula: 0008/02
:verifies: DS_PARSE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 式を parse_expression に渡し、戻り値の3要素タプルまたは例外コードを記録する。
:exp_left: 8
:exp_symbol: /
:exp_right: 2
:exp_error: なし
:criterion: 戻り値と例外有無が期待値と一致すること。
```

:::

:::{dropdown} U1-04（TC_LONG）｜左辺が5桁

```{test} 左辺が5桁
:id: TC_LONG
:checks: UT_PARSE
:covers: TV_LIMIT
:case_no: U1-04
:formula: 10000+2
:verifies: DS_PARSE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 式を parse_expression に渡し、戻り値の3要素タプルまたは例外コードを記録する。
:exp_left: なし
:exp_symbol: なし
:exp_right: なし
:exp_error: InvalidExpression
:criterion: 指定の例外を送出し、戻り値を返さないこと。
```

:::

:::{dropdown} U1-05（TC_LONG_RIGHT）｜右辺が5桁

```{test} 右辺が5桁
:id: TC_LONG_RIGHT
:checks: UT_PARSE
:covers: TV_LIMIT
:case_no: U1-05
:formula: 8+00002
:verifies: DS_PARSE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 式を parse_expression に渡し、戻り値の3要素タプルまたは例外コードを記録する。
:exp_left: なし
:exp_symbol: なし
:exp_right: なし
:exp_error: InvalidExpression
:criterion: 指定の例外を送出し、戻り値を返さないこと。
```

:::

:::{dropdown} U1-06（TC_ZERO）｜先頭ゼロを含むゼロ除算

```{test} 先頭ゼロを含むゼロ除算
:id: TC_ZERO
:checks: UT_PARSE
:covers: TV_ZERO
:case_no: U1-06
:formula: 8/00
:verifies: DS_PARSE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 式を parse_expression に渡し、戻り値の3要素タプルまたは例外コードを記録する。
:exp_left: なし
:exp_symbol: なし
:exp_right: なし
:exp_error: DivisionByZero
:criterion: 指定の例外を送出し、戻り値を返さないこと。
```

:::

:::{dropdown} U1-07（TC_DECIMAL）｜小数を拒否

```{test} 小数を拒否
:id: TC_DECIMAL
:checks: UT_PARSE
:covers: TV_SYNTAX
:case_no: U1-07
:formula: 1.5+2
:verifies: DS_PARSE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 式を parse_expression に渡し、戻り値の3要素タプルまたは例外コードを記録する。
:exp_left: なし
:exp_symbol: なし
:exp_right: なし
:exp_error: InvalidExpression
:criterion: 指定の例外を送出し、戻り値を返さないこと。
```

:::

:::{dropdown} U1-08（TC_EXTRA）｜演算子が複数

```{test} 演算子が複数
:id: TC_EXTRA
:checks: UT_PARSE
:covers: TV_SYNTAX
:case_no: U1-08
:formula: 8+2-1
:verifies: DS_PARSE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 式を parse_expression に渡し、戻り値の3要素タプルまたは例外コードを記録する。
:exp_left: なし
:exp_symbol: なし
:exp_right: なし
:exp_error: InvalidExpression
:criterion: 指定の例外を送出し、戻り値を返さないこと。
```

:::

::::

## U2　ブロックの構築

::::{dropdown} U2 のテスト項目一覧を開く（4件：U2-01〜U2-04）

:::{dropdown} U2-01（TC_BLOCK_ADD）｜加算の構築

```{test} 加算の構築
:id: TC_BLOCK_ADD
:checks: UT_MODEL
:covers: TV_BLOCK
:case_no: U2-01
:operator_name: 加算
:verifies: DS_MODEL
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: build_model に左辺8、右辺2と指定の演算子を渡し、ブロック種別、定数、端子順、配置を照合する。
:exp_block: Add
:exp_values: 8・2
:exp_wires: 規定の3本
:exp_layout: 規定位置
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} U2-02（TC_BLOCK_SUBTRACT）｜減算の構築

```{test} 減算の構築
:id: TC_BLOCK_SUBTRACT
:checks: UT_MODEL
:covers: TV_BLOCK
:case_no: U2-02
:operator_name: 減算
:verifies: DS_MODEL
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: build_model に左辺8、右辺2と指定の演算子を渡し、ブロック種別、定数、端子順、配置を照合する。
:exp_block: Subtract
:exp_values: 8・2
:exp_wires: 規定の3本
:exp_layout: 規定位置
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} U2-03（TC_BLOCK_MULTIPLY）｜乗算の構築

```{test} 乗算の構築
:id: TC_BLOCK_MULTIPLY
:checks: UT_MODEL
:covers: TV_BLOCK
:case_no: U2-03
:operator_name: 乗算
:verifies: DS_MODEL
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: build_model に左辺8、右辺2と指定の演算子を渡し、ブロック種別、定数、端子順、配置を照合する。
:exp_block: Multiply
:exp_values: 8・2
:exp_wires: 規定の3本
:exp_layout: 規定位置
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} U2-04（TC_BLOCK_DIVIDE）｜除算の構築

```{test} 除算の構築
:id: TC_BLOCK_DIVIDE
:checks: UT_MODEL
:covers: TV_BLOCK
:case_no: U2-04
:operator_name: 除算
:verifies: DS_MODEL
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: build_model に左辺8、右辺2と指定の演算子を渡し、ブロック種別、定数、端子順、配置を照合する。
:exp_block: Divide
:exp_values: 8・2
:exp_wires: 規定の3本
:exp_layout: 規定位置
:criterion: すべての観測点で期待値と一致すること。
```

:::

::::

## U3　生成処理の異常応答

::::{dropdown} U3 のテスト項目一覧を開く（6件：U3-01〜U3-06）

:::{dropdown} U3-01（TC_EXIT）｜異常終了

```{test} 異常終了
:id: TC_EXIT
:checks: UT_RUN
:covers: TV_RESPONSE
:case_no: U3-01
:fault: 異常終了
:verifies: IMP_ENGINE
:template: case
:pre: 共通設定を適用し、実行前に既存モデルを配置する。
:input_note: 既存モデルあり
:stimulus: [[input_conditions()]]
:steps: 既存モデルを配置した状態で生成処理に指定の障害を与え、送出例外、元のバイト列、ログ末尾を確認する。
:exp_error: StubError
:exp_file: 保持
:exp_tail: error
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} U3-02（TC_BAD_JSON）｜不正JSON

```{test} 不正JSON
:id: TC_BAD_JSON
:checks: UT_RUN
:covers: TV_RESPONSE
:case_no: U3-02
:fault: 不正JSON
:verifies: IMP_ENGINE
:template: case
:pre: 共通設定を適用し、実行前に既存モデルを配置する。
:input_note: 既存モデルあり
:stimulus: [[input_conditions()]]
:steps: 既存モデルを配置した状態で生成処理に指定の障害を与え、送出例外、元のバイト列、ログ末尾を確認する。
:exp_error: StubError
:exp_file: 保持
:exp_tail: error
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} U3-03（TC_BAD_MODEL）｜ブロック欠落

```{test} ブロック欠落
:id: TC_BAD_MODEL
:checks: UT_RUN
:covers: TV_RESPONSE
:case_no: U3-03
:fault: ブロック欠落
:verifies: IMP_ENGINE
:template: case
:pre: 共通設定を適用し、実行前に既存モデルを配置する。
:input_note: 既存モデルあり
:stimulus: [[input_conditions()]]
:steps: 既存モデルを配置した状態で生成処理に指定の障害を与え、送出例外、元のバイト列、ログ末尾を確認する。
:exp_error: StubError
:exp_file: 保持
:exp_tail: error
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} U3-04（TC_SAVE_ERROR）｜置換拒否

```{test} 置換拒否
:id: TC_SAVE_ERROR
:checks: UT_RUN
:covers: TV_STORAGE
:case_no: U3-04
:fault: 置換拒否
:verifies: IMP_ENGINE, SP_SAVE_ERROR
:template: case
:pre: 共通設定を適用し、実行前に既存モデルを配置する。
:input_note: 既存モデルあり
:stimulus: [[input_conditions()]]
:steps: 既存モデルを配置した状態で生成処理に指定の障害を与え、送出例外、元のバイト列、ログ末尾を確認する。
:exp_error: SaveError
:exp_file: 保持
:exp_tail: error
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} U3-05（TC_LOG_ERROR）｜ログ先がディレクトリ

```{test} ログ先がディレクトリ
:id: TC_LOG_ERROR
:checks: UT_RUN
:covers: TV_STORAGE
:case_no: U3-05
:fault: ログ先がディレクトリ
:verifies: IMP_ENGINE, SP_ERROR_LOG
:template: case
:pre: 共通設定を適用し、実行前に既存モデルを配置する。
:input_note: 既存モデルあり
:stimulus: [[input_conditions()]]
:steps: 既存モデルを配置した状態で生成処理に指定の障害を与え、送出例外、元のバイト列、ログ末尾を確認する。
:exp_error: LogError
:exp_file: 保持
:exp_tail: 記録なし
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} U3-06（TC_ALIAS）｜出力とログが同一

```{test} 出力とログが同一
:id: TC_ALIAS
:checks: UT_RUN
:covers: TV_STORAGE
:case_no: U3-06
:fault: 出力とログが同一
:verifies: IMP_ENGINE, SP_CONFLICT
:template: case
:pre: 共通設定を適用し、実行前に既存モデルを配置する。
:input_note: 既存モデルあり
:stimulus: [[input_conditions()]]
:steps: 既存モデルを配置した状態で生成処理に指定の障害を与え、送出例外、元のバイト列、ログ末尾を確認する。
:exp_error: InvalidPath
:exp_file: 保持
:exp_tail: 記録なし
:criterion: すべての観測点で期待値と一致すること。
```

:::

::::

## E1　式の入力と出力先の選択

::::{dropdown} E1 のテスト項目一覧を開く（20件：E1-01〜E1-20）

:::{dropdown} E1-01（TC_DIGIT）｜数字を順に追記

```{test} 数字を順に追記
:id: TC_DIGIT
:checks: TS_INPUT
:covers: TV_DIGIT
:case_no: E1-01
:keys: 1234567890
:verifies: REQ_INPUT, SP_DIGIT
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 1234567890
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-02（TC_OPERATOR）｜加算キーと内部記号

```{test} 加算キーと内部記号
:id: TC_OPERATOR
:checks: TS_INPUT
:covers: TV_OPERATOR
:case_no: E1-02
:keys: 8+
:verifies: SP_OPERATOR
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 8+
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-03（TC_BACK）｜末尾だけ削除

```{test} 末尾だけ削除
:id: TC_BACK
:checks: TS_INPUT
:covers: TV_DELETE
:case_no: E1-03
:keys: 8+2⌫
:verifies: SP_BACK
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 8+
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-04（TC_CLEAR）｜全体を消去

```{test} 全体を消去
:id: TC_CLEAR
:checks: TS_INPUT
:covers: TV_CLEAR
:case_no: E1-04
:keys: 8+2C
:verifies: SP_CLEAR
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 空
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-05（TC_PICK）｜別名を選択

```{test} 別名を選択
:id: TC_PICK
:checks: TS_INPUT
:covers: TV_PICK
:case_no: E1-05
:selection: 別名を選択
:verifies: SP_PICK
:template: case
:pre: 共通設定を適用し、式欄に 8+2 を入力した状態とする。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 参照ボタンを押し、指定のファイル選択結果を返す。
:exp_display: 8+2
:exp_path: 別名
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-06（TC_CANCEL）｜キャンセル

```{test} キャンセル
:id: TC_CANCEL
:checks: TS_INPUT
:covers: TV_PICK
:case_no: E1-06
:selection: キャンセル
:verifies: SP_CANCEL
:template: case
:pre: 共通設定を適用し、式欄に 8+2 を入力した状態とする。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 参照ボタンを押し、指定のファイル選択結果を返す。
:exp_display: 8+2
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-07（TC_INCOMPLETE）｜右辺なし

```{test} 右辺なし
:id: TC_INCOMPLETE
:checks: TS_INPUT
:covers: TV_REJECT
:case_no: E1-07
:formula: 8+
:verifies: SP_SYNTAX
:template: case
:pre: 共通設定を適用し、入力・時系列に示す式を入力する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 不正な式で生成を押し、式表示の保持とエラー通知を確認する。
:exp_display: 8+
:exp_path: 既定
:exp_message: InvalidExpression
:exp_starts: 0
:criterion: 生成処理を起動せず、式表示・出力先・通知が期待値と一致すること。
```

:::

:::{dropdown} E1-08（TC_DIGITS）｜上限を超える桁数

```{test} 上限を超える桁数
:id: TC_DIGITS
:checks: TS_INPUT
:covers: TV_REJECT
:case_no: E1-08
:formula: 10000+2
:verifies: SP_LIMIT
:template: case
:pre: 共通設定を適用し、入力・時系列に示す式を入力する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 不正な式で生成を押し、式表示の保持とエラー通知を確認する。
:exp_display: 10000+2
:exp_path: 既定
:exp_message: InvalidExpression
:exp_starts: 0
:criterion: 生成処理を起動せず、式表示・出力先・通知が期待値と一致すること。
```

:::

:::{dropdown} E1-09（TC_DIV_ZERO）｜除数がゼロ

```{test} 除数がゼロ
:id: TC_DIV_ZERO
:checks: TS_INPUT
:covers: TV_REJECT
:case_no: E1-09
:formula: 8/0
:verifies: SP_ZERO
:template: case
:pre: 共通設定を適用し、入力・時系列に示す式を入力する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 不正な式で生成を押し、式表示の保持とエラー通知を確認する。
:exp_display: 8/0
:exp_path: 既定
:exp_message: DivisionByZero
:exp_starts: 0
:criterion: 生成処理を起動せず、式表示・出力先・通知が期待値と一致すること。
```

:::

:::{dropdown} E1-10（TC_DIGIT_ONE）｜数字を1回入力

```{test} 数字を1回入力
:id: TC_DIGIT_ONE
:checks: TS_INPUT
:covers: TV_DIGIT
:case_no: E1-10
:keys: 8
:verifies: SP_DIGIT
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 8
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-11（TC_DIGIT_REPEAT）｜同じ数字を連続入力

```{test} 同じ数字を連続入力
:id: TC_DIGIT_REPEAT
:checks: TS_INPUT
:covers: TV_DIGIT
:case_no: E1-11
:keys: 00
:verifies: SP_DIGIT
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 00
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-12（TC_OP_MINUS）｜減算キーと内部記号

```{test} 減算キーと内部記号
:id: TC_OP_MINUS
:checks: TS_INPUT
:covers: TV_OPERATOR
:case_no: E1-12
:keys: 8-
:verifies: SP_OPERATOR
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 8-
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-13（TC_OP_MULTIPLY）｜乗算キーと内部記号

```{test} 乗算キーと内部記号
:id: TC_OP_MULTIPLY
:checks: TS_INPUT
:covers: TV_OPERATOR
:case_no: E1-13
:keys: 8*
:verifies: SP_OPERATOR
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 8*
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-14（TC_OP_DIVIDE）｜除算キーと内部記号

```{test} 除算キーと内部記号
:id: TC_OP_DIVIDE
:checks: TS_INPUT
:covers: TV_OPERATOR
:case_no: E1-14
:keys: 8/
:verifies: SP_OPERATOR
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 8/
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-15（TC_BACK_EMPTY）｜空の式表示で削除

```{test} 空の式表示で削除
:id: TC_BACK_EMPTY
:checks: TS_INPUT
:covers: TV_DELETE
:case_no: E1-15
:keys: ⌫
:verifies: SP_BACK
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 空
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-16（TC_BACK_ONE）｜1文字の式表示で削除

```{test} 1文字の式表示で削除
:id: TC_BACK_ONE
:checks: TS_INPUT
:covers: TV_DELETE
:case_no: E1-16
:keys: 0⌫
:verifies: SP_BACK
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 空
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-17（TC_BACK_REPEAT）｜複数文字の式表示で連続削除

```{test} 複数文字の式表示で連続削除
:id: TC_BACK_REPEAT
:checks: TS_INPUT
:covers: TV_DELETE
:case_no: E1-17
:keys: 8+2⌫⌫
:verifies: SP_BACK
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 8
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-18（TC_CLEAR_EMPTY）｜空の式表示でクリア

```{test} 空の式表示でクリア
:id: TC_CLEAR_EMPTY
:checks: TS_INPUT
:covers: TV_CLEAR
:case_no: E1-18
:keys: C
:verifies: SP_CLEAR
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 空
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-19（TC_CLEAR_ONE）｜1文字の式表示でクリア

```{test} 1文字の式表示でクリア
:id: TC_CLEAR_ONE
:checks: TS_INPUT
:covers: TV_CLEAR
:case_no: E1-19
:keys: 0C
:verifies: SP_CLEAR
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 空
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E1-20（TC_CLEAR_REPEAT）｜複数文字の式表示で連続クリア

```{test} 複数文字の式表示で連続クリア
:id: TC_CLEAR_REPEAT
:checks: TS_INPUT
:covers: TV_CLEAR
:case_no: E1-20
:keys: 8+2CC
:verifies: SP_CLEAR
:template: case
:pre: 共通設定を適用し、空の式表示から開始する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 空の式表示から指定のキーを順に押し、操作後の式表示を確認する。⌫ は削除、C はクリア、* と / はそれぞれ画面上の × と ÷ キーである。
:exp_display: 空
:exp_path: 既定
:exp_message: 操作なし
:exp_starts: 0
:criterion: すべての観測点で期待値と一致すること。
```

:::

::::

## E2　四則演算モデルの生成

::::{dropdown} E2 のテスト項目一覧を開く（5件：E2-01〜E2-05）

:::{dropdown} E2-01（TC_ADD）｜加算モデルの生成

```{test} 加算モデルの生成
:id: TC_ADD
:checks: TS_MODEL
:covers: TV_MODEL
:case_no: E2-01
:operator_name: 加算
:right_value: 2
:verifies: REQ_MODEL, SP_ADD, SP_CONSTANT, SP_WIRE, SP_LAYOUT, SP_PREVIEW
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 電卓で左辺8、指定の演算と右辺を入力して生成する。保存 JSON の内容と画面プレビューの OP を照合する。
:exp_block: Add
:exp_values: 8・2
:exp_wires: 規定の3本
:exp_layout: 規定位置
:exp_preview: Add
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E2-02（TC_SUB）｜減算モデルの生成

```{test} 減算モデルの生成
:id: TC_SUB
:checks: TS_MODEL
:covers: TV_MODEL
:case_no: E2-02
:operator_name: 減算
:right_value: 2
:verifies: SP_SUB
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 電卓で左辺8、指定の演算と右辺を入力して生成する。保存 JSON の内容と画面プレビューの OP を照合する。
:exp_block: Subtract
:exp_values: 8・2
:exp_wires: 規定の3本
:exp_layout: 規定位置
:exp_preview: Subtract
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E2-03（TC_MUL）｜乗算モデルの生成

```{test} 乗算モデルの生成
:id: TC_MUL
:checks: TS_MODEL
:covers: TV_MODEL
:case_no: E2-03
:operator_name: 乗算
:right_value: 2
:verifies: SP_MUL
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 電卓で左辺8、指定の演算と右辺を入力して生成する。保存 JSON の内容と画面プレビューの OP を照合する。
:exp_block: Multiply
:exp_values: 8・2
:exp_wires: 規定の3本
:exp_layout: 規定位置
:exp_preview: Multiply
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E2-04（TC_DIV）｜除算モデルの生成

```{test} 除算モデルの生成
:id: TC_DIV
:checks: TS_MODEL
:covers: TV_MODEL
:case_no: E2-04
:operator_name: 除算
:right_value: 2
:verifies: SP_DIV
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 電卓で左辺8、指定の演算と右辺を入力して生成する。保存 JSON の内容と画面プレビューの OP を照合する。
:exp_block: Divide
:exp_values: 8・2
:exp_wires: 規定の3本
:exp_layout: 規定位置
:exp_preview: Divide
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E2-05（TC_DIV_ONE）｜除算モデルの生成（除数1）

```{test} 除算モデルの生成（除数1）
:id: TC_DIV_ONE
:checks: TS_MODEL
:covers: TV_MODEL
:case_no: E2-05
:operator_name: 除算
:right_value: 1
:verifies: SP_DIV
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 電卓で左辺8、指定の演算と右辺を入力して生成する。保存 JSON の内容と画面プレビューの OP を照合する。
:exp_block: Divide
:exp_values: 8・1
:exp_wires: 規定の3本
:exp_layout: 規定位置
:exp_preview: Divide
:criterion: すべての観測点で期待値と一致すること。
```

:::

::::

## E3　起動・終了とファイル出力

::::{dropdown} E3 のテスト項目一覧を開く（12件：E3-01〜E3-12）

:::{dropdown} E3-01（TC_START）｜生成と終了を確認

```{test} 生成と終了を確認
:id: TC_START
:checks: TS_RUN
:covers: TV_SAVE
:case_no: E3-01
:prior: なし
:history: なし
:verifies: REQ_RUN, SP_START, SP_BUSY, SP_CLOSE, SP_SAVE, SP_COMPLETE, SP_LOG
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 生成中にもう一度生成を試みる。ボタンの無効化、子プロセスの終了回収、出力 JSON、ログ順序を確認する。
:exp_message: 生成完了
:exp_starts: 1
:exp_closed: 回収済み
:exp_file: 新規
:exp_events: 正常
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-02（TC_OVERWRITE）｜既存モデルを置換して追記

```{test} 既存モデルを置換して追記
:id: TC_OVERWRITE
:checks: TS_RUN
:covers: TV_SAVE
:case_no: E3-02
:prior: あり
:history: あり
:verifies: SP_REPLACE, SP_APPEND
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 生成中にもう一度生成を試みる。ボタンの無効化、子プロセスの終了回収、出力 JSON、ログ順序を確認する。
:exp_message: 生成完了
:exp_starts: 1
:exp_closed: 回収済み
:exp_file: 全置換
:exp_events: 追記・正常
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-03（TC_NEW_LOG）｜既存モデルを置換して新規記録

```{test} 既存モデルを置換して新規記録
:id: TC_NEW_LOG
:checks: TS_RUN
:covers: TV_SAVE
:case_no: E3-03
:prior: あり
:history: なし
:verifies: SP_REPLACE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 生成中にもう一度生成を試みる。ボタンの無効化、子プロセスの終了回収、出力 JSON、ログ順序を確認する。
:exp_message: 生成完了
:exp_starts: 1
:exp_closed: 回収済み
:exp_file: 全置換
:exp_events: 正常
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-04（TC_RESPONSE）｜ブロック欠落・既存モデルなし

```{test} ブロック欠落・既存モデルなし
:id: TC_RESPONSE
:checks: TS_RUN
:covers: TV_STOP
:case_no: E3-04
:response_kind: ブロック欠落
:prior: なし
:verifies: SP_RESPONSE, SP_ERROR_LOG
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 異常応答または応答停止を模した子プロセスを使い、画面の通知、プロセス回収、保存先、ログ順序を照合する。
:exp_message: StubError
:exp_starts: 1
:exp_closed: 回収済み
:exp_file: 未作成
:exp_events: 異常
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-05（TC_PROTECT）｜ブロック欠落・既存モデルあり

```{test} ブロック欠落・既存モデルあり
:id: TC_PROTECT
:checks: TS_RUN
:covers: TV_STOP
:case_no: E3-05
:response_kind: ブロック欠落
:prior: あり
:verifies: SP_PRESERVE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 異常応答または応答停止を模した子プロセスを使い、画面の通知、プロセス回収、保存先、ログ順序を照合する。
:exp_message: StubError
:exp_starts: 1
:exp_closed: 回収済み
:exp_file: 保持
:exp_events: 異常
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-06（TC_TIMEOUT）｜応答停止・既存モデルあり

```{test} 応答停止・既存モデルあり
:id: TC_TIMEOUT
:checks: TS_RUN
:covers: TV_STOP
:case_no: E3-06
:response_kind: 応答停止
:prior: あり
:verifies: SP_TIMEOUT, SP_PRESERVE
:template: case
:pre: 共通設定を適用し、応答期限を 0.2秒 に短縮する。
:input_note: 期限0.2秒
:stimulus: [[input_conditions()]]
:steps: 応答停止を模した子プロセスを使い、期限超過後の強制終了・回収、画面の通知、既存モデルの保持、ログ順序を照合する。
:exp_message: Timeout
:exp_starts: 1
:exp_closed: 回収済み
:exp_file: 保持
:exp_events: 異常
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-07（TC_RELATIVE）｜相対パス

```{test} 相対パス
:id: TC_RELATIVE
:checks: TS_RUN
:covers: TV_PATH
:case_no: E3-07
:path_kind: 相対パス
:verifies: SP_ABSOLUTE
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 出力先欄に指定のパスを入力して生成を押し、画面の応答、ファイルの有無、ログを確認する。
:exp_message: InvalidPath
:exp_starts: 0
:exp_closed: 起動なし
:exp_file: 未作成
:exp_events: 入力拒否
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-08（TC_EXTENSION）｜拡張子.txt

```{test} 拡張子.txt
:id: TC_EXTENSION
:checks: TS_RUN
:covers: TV_PATH
:case_no: E3-08
:path_kind: 拡張子.txt
:verifies: SP_SUFFIX
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 出力先欄に指定のパスを入力して生成を押し、画面の応答、ファイルの有無、ログを確認する。
:exp_message: InvalidPath
:exp_starts: 0
:exp_closed: 起動なし
:exp_file: 未作成
:exp_events: 入力拒否
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-09（TC_NO_DIR）｜親なし

```{test} 親なし
:id: TC_NO_DIR
:checks: TS_RUN
:covers: TV_PATH
:case_no: E3-09
:path_kind: 親なし
:verifies: SP_FOLDER
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 出力先欄に指定のパスを入力して生成を押し、画面の応答、ファイルの有無、ログを確認する。
:exp_message: InvalidPath
:exp_starts: 0
:exp_closed: 起動なし
:exp_file: 未作成
:exp_events: 入力拒否
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-10（TC_UPPER）｜拡張子.JSON

```{test} 拡張子.JSON
:id: TC_UPPER
:checks: TS_RUN
:covers: TV_PATH
:case_no: E3-10
:path_kind: 拡張子.JSON
:verifies: SP_SUFFIX
:template: case
:pre: 共通設定を適用し、入力・時系列に示す条件だけを変更する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 出力先欄に指定のパスを入力して生成を押し、画面の応答、ファイルの有無、ログを確認する。
:exp_message: 生成完了
:exp_starts: 1
:exp_closed: 回収済み
:exp_file: 新規
:exp_events: 正常
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-11（TC_SAVE_FAIL）｜既存モデルの置換に失敗

```{test} 既存モデルの置換に失敗
:id: TC_SAVE_FAIL
:checks: TS_RUN
:covers: TV_WRITE
:case_no: E3-11
:fault: 置換拒否
:verifies: SP_SAVE_ERROR, SP_ERROR_LOG
:template: case
:pre: 既存モデルを配置し、一時ファイルからの置換時に権限エラーを発生させる。
:input_note: 既存モデルあり
:stimulus: [[input_conditions()]]
:steps: 生成を押し、画面通知、子プロセスの起動・回収、モデルのバイト列、ログの順序と理由コードを照合する。
:exp_message: SaveError
:exp_starts: 1
:exp_closed: 回収済み
:exp_file: 保持
:exp_events: 保存失敗
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E3-12（TC_SAME_PATH）｜モデルとログのパスが競合

```{test} モデルとログのパスが競合
:id: TC_SAME_PATH
:checks: TS_RUN
:covers: TV_WRITE
:case_no: E3-12
:fault: 出力とログが同一
:verifies: SP_CONFLICT, SP_ERROR_LOG
:template: case
:pre: 既存モデルを配置し、そのパスをログの出力先にも指定する。
:input_note: 既存モデルあり
:stimulus: [[input_conditions()]]
:steps: 生成を押し、通知と起動数を確認する。モデルのバイト列にログの追記を含む変更がないことを確認する。
:exp_message: InvalidPath
:exp_starts: 0
:exp_closed: 起動なし
:exp_file: 保持
:exp_events: 記録なし
:criterion: すべての観測点で期待値と一致すること。
```

:::

::::

## E4　起動設定と生成中の操作

::::{dropdown} E4 のテスト項目一覧を開く（2件：E4-01〜E4-02）

:::{dropdown} E4-01（TC_RETRY）｜生成中の再操作と完了後の復帰

```{test} 生成中の再操作と完了後の復帰
:id: TC_RETRY
:checks: TS_SESSION
:covers: TV_SESSION
:case_no: E4-01
:action: 再生成
:verifies: SP_INI, SP_BUSY, SP_DEADLINE
:template: case
:pre: 作業フォルダとは別の場所の INI でモデルとログの相対パスを指定する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 生成中にもう一度生成を試みる。操作制限、起動数、スタブに渡す応答期限、完了後の通知と操作可否、モデルとログの保存先を確認する。
:exp_config: INI基準
:exp_timeout: 10秒
:exp_controls: すべて無効
:exp_starts: 1
:exp_message: 生成完了
:exp_window: 操作可能
:criterion: すべての観測点で期待値と一致すること。
```

:::

:::{dropdown} E4-02（TC_CLOSE_WAIT）｜生成中の終了要求と保存完了待ち

```{test} 生成中の終了要求と保存完了待ち
:id: TC_CLOSE_WAIT
:checks: TS_SESSION
:covers: TV_SESSION
:case_no: E4-02
:action: 閉じる
:verifies: SP_INI, SP_BUSY, SP_DEADLINE, SP_WAIT_CLOSE
:template: case
:pre: 作業フォルダとは別の場所の INI でモデルとログの相対パスを指定する。
:input_note: —
:stimulus: [[input_conditions()]]
:steps: 生成中に画面を閉じる操作を行う。操作制限、起動数、スタブに渡す応答期限、待機通知、モデルとログの保存先、処理完了後の画面終了を確認する。
:exp_config: INI基準
:exp_timeout: 10秒
:exp_controls: すべて無効
:exp_starts: 1
:exp_message: 生成処理の終了を待っています。
:exp_window: 終了
:criterion: すべての観測点で期待値と一致すること。
```

:::

::::
