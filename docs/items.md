# テスト項目の詳細

テスト項目 No. から、手順・合否基準・検証対象・実行結果をたどれます。

## 設定読込

```{test} 行数上限を整数として読み込み、INI を基準に相対パスを解決する
:id: TC_INI
:checks: UT_CONFIG
:covers: TV_CONFIG
:case_no: U1-01
:path_mode: 相対
:limit_value: 1000
:verifies: IMP_INI, DS_CSV
:template: case
:pre: カレントディレクトリとは別のディレクトリにテスト用 INI を配置する
:input_note: 起動元とは別の場所に配置した INI を読み込み、backend は stub とする。
:stimulus: [[input_conditions()]]
:steps: load_config に INI パスを渡し、入出力パス、行数上限、バックエンドを確認する
:expected: INI 基準で入出力パスを解決し、行数上限を整数1000、バックエンドを stub として読み込む
:criterion: 入出力パス、上限の値と型、バックエンドが設定と一致すること
```

```{test} 不正な行数上限を拒否する
:id: TC_INI_BAD
:checks: UT_CONFIG
:covers: TV_CONFIG
:case_no: U1-02
:path_mode: 相対
:limit_value: ten
:verifies: IMP_INI
:template: case
:pre: 行数上限以外は有効なテスト用 INI を用意する
:input_note: 起動元とは別の場所に配置した INI を読み込み、backend は stub とする。
:stimulus: [[input_conditions()]]
:steps: load_config に INI パスを渡し、例外を確認する
:expected: ConfigError が発生する
:criterion: 例外が不正な設定を示すこと
```

## CSV の解析と必須列検証

```{test} BOM なしの有効な CSV を受理する
:id: TC_COL_PLAIN
:checks: UT_CSV
:covers: TV_DOMAIN
:case_no: U2-01
:csv_bom: なし
:csv_columns: 3列
:verifies: IMP_PY
:template: case
:pre: 一時ディレクトリと行数上限1,000を用意する
:input_note: UTF-8 の CSV に信号を1件入れる。
:stimulus: [[input_conditions()]]
:steps: CSV パスと上限を指定して read_signals を呼び出す
:expected: 信号1件を読み込み、Name、DataType、Unit を保持する
:criterion: 読み込んだ1件の全項目が入力と一致すること
```

```{test} UTF-8 BOM 付きの有効な CSV を受理する
:id: TC_COL_VALID
:checks: UT_CSV
:covers: TV_DOMAIN
:case_no: U2-02
:csv_bom: あり
:csv_columns: 3列
:verifies: IMP_PY
:template: case
:pre: 一時ディレクトリと正の行数上限を用意する
:input_note: UTF-8 の CSV に信号を1件入れる。
:stimulus: [[input_conditions()]]
:steps: CSV パスと上限を指定して read_signals を呼び出す
:expected: 信号1件を読み込み、Name、DataType、Unit を保持する
:criterion: 件数が1で、Name、DataType、Unit が入力とすべて一致すること
```

```{test} Unit 列が欠けた CSV を拒否する
:id: TC_COL_MISSING
:checks: UT_CSV
:covers: TV_DOMAIN
:case_no: U2-03
:csv_bom: なし
:csv_columns: Unit欠落
:verifies: IMP_PY
:template: case
:pre: 一時ディレクトリと正の行数上限を用意する
:input_note: UTF-8 の CSV に信号を1件入れる。
:stimulus: [[input_conditions()]]
:steps: CSV パスと上限を指定して read_signals を呼び出し、例外を確認する
:expected: CsvMissingColumn が発生する
:criterion: 例外が必須列欠落を示すこと
```

```{test} BOM が付いていても Unit 列欠落を検出する
:id: TC_COL_BOM_MISSING
:checks: UT_CSV
:covers: TV_DOMAIN
:case_no: U2-04
:csv_bom: あり
:csv_columns: Unit欠落
:verifies: IMP_PY
:template: case
:pre: 一時ディレクトリと行数上限1,000を用意する
:input_note: UTF-8 の CSV に信号を1件入れる。
:stimulus: [[input_conditions()]]
:steps: CSV パスと上限を指定して read_signals を呼び出す
:expected: CsvMissingColumn で Unit 列の欠落を報告する
:criterion: 例外メッセージが CsvMissingColumn: Unit と一致すること
```

## バックエンドの JSON 応答

```{test} Python スタブが空の信号配列を応答に反映する
:id: TC_STUB_EMPTY
:checks: UT_STUB
:covers: TV_STUB
:case_no: U3-01
:signal_count: 0
:payload: 空配列
:verifies: IMP_MATLAB
:template: case
:pre: 一時ディレクトリに要求パスと応答パスを用意する
:input_note: 要求 JSON の signals をスタブに渡す。
:stimulus: [[input_conditions()]]
:steps: import_signals に要求パスと応答パスを渡し、応答 JSON を読み込む
:expected: 応答の count が0で、signals は空配列となる
:criterion: 件数0と空配列を持つ応答 JSON と一致すること
```

```{test} Python スタブが1件の要求 JSON を応答に反映する
:id: TC_STUB
:checks: UT_STUB
:covers: TV_STUB
:case_no: U3-02
:signal_count: 1
:payload: 単一要素
:verifies: IMP_MATLAB
:template: case
:pre: 一時ディレクトリに要求パスと応答パスを用意する
:input_note: 要求 JSON の signals をスタブに渡す。
:stimulus: [[input_conditions()]]
:steps: import_signals に要求パスと応答パスを渡し、応答 JSON を読み込む
:expected: 応答の count が1で、signals に要求と同じ信号が1件含まれる
:criterion: 応答の件数と信号の値が要求と完全に一致すること
```

```{test} Python スタブが複数件の入力順と内容を保持する
:id: TC_STUB_MULTI
:checks: UT_STUB
:covers: TV_STUB
:case_no: U3-03
:signal_count: 3
:payload: 複数要素
:verifies: IMP_MATLAB
:template: case
:pre: 一時ディレクトリに要求パスと応答パスを用意する
:input_note: 要求 JSON の signals をスタブに渡す。
:stimulus: [[input_conditions()]]
:steps: import_signals に要求パスと応答パスを渡し、応答 JSON を読み込む
:expected: 応答の count が3で、signals に入力順で全件が含まれる
:criterion: 件数と信号の順序・全項目が入力と一致すること
```

## 取込コマンドの起動と終了

```{test} 999行の CSV を取り込む
:id: TC_ROWS_999
:checks: TS_IMPORT
:covers: TV_LIMIT
:case_no: E1-01
:row_count: 999
:prior_output: なし
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI と入力 CSV を用意する
:input_note: 上限は1,000行。必須3列を備えた CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、出力 JSON を確認する
:expected: 終了コード0を返し、標準出力に count=999 と backend=stub、JSON に同件数の信号データが出力される
:criterion: 標準出力の件数とバックエンド、JSON の count と全件の信号データが期待値と一致すること
```

```{test} 1,000行の CSV を取り込む
:id: TC_ROWS_1000
:checks: TS_IMPORT
:covers: TV_LIMIT
:case_no: E1-02
:row_count: 1000
:prior_output: なし
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI と入力 CSV を用意する
:input_note: 上限は1,000行。必須3列を備えた CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、出力 JSON を確認する
:expected: 終了コード0を返し、標準出力に count=1000 と backend=stub、JSON に同件数の信号データが出力される
:criterion: 標準出力の件数とバックエンド、JSON の count と全件の信号データが期待値と一致すること
```

```{test} 上限を超える1,001行の CSV を拒否する
:id: TC_ROWS_1001
:checks: TS_IMPORT
:covers: TV_LIMIT
:case_no: E1-03
:row_count: 1001
:prior_output: 5件
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI と信号5件の既存出力を用意する
:input_note: 上限は1,000行。必須3列を備えた CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準エラー出力、出力ファイルを確認する
:expected: 終了コード1を返し、標準エラー出力に CsvRowLimitExceeded を出力して、既存出力は保持する
:criterion: 終了コードとエラー名が一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} Unit 列欠落時に既存出力を保持する
:id: TC_MISSING_COL
:checks: TS_IMPORT
:covers: TV_FAULT
:case_no: E1-04
:csv_columns: Unit欠落
:prior_output: 5件
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI と信号5件の既存出力を用意する
:input_note: 上限は1,000行。データ10行の CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準エラー出力、出力ファイルを確認する
:expected: 終了コード1を返し、標準エラー出力に CsvMissingColumn を出力して、既存出力は保持する
:criterion: 終了コードとエラー名が一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} Windows バッチが正常・異常の終了コードを伝える
:id: TC_BATCH
:checks: TS_IMPORT
:covers: TV_BATCH
:case_no: E1-05
:launcher: run.bat
:limit_value: 1000→bad
:verifies: IMP_BATCH, SP_CSV
:template: case
:pre: Windows 上で run.bat を起動できる環境と、信号1件を含む正常な CSV を用意する
:input_note: Windows で信号1件の CSV を使い、設定変更前後に起動する。
:stimulus: [[input_conditions()]]
:steps: cmd.exe から --config で設定を渡して実際の run.bat を起動し、正常時と設定変更後の終了コード・出力を確認する
:expected: 正常時は終了コード0と1件の JSON を出力し、設定変更後は終了コード1と ConfigError を返して既存 JSON は保持する
:criterion: 終了コードと出力が契約に一致し、不正な設定で既存出力をバイト単位で保持すること
```

## 既存 JSON の全置換と復帰

```{test} 正常な入力で既存出力を全置換する
:id: TC_REPLACE
:checks: TS_OUTPUT
:covers: TV_STATE
:case_no: E2-01
:previous_run: なし
:prior_output: 5件
:row_count: 3
:verifies: SP_CSV
:template: case
:pre: 信号5件の既存出力を用意する
:input_note: 既存と異なる信号名の正常な CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、出力 JSON を確認する
:expected: 終了コード0で既存出力を全置換し、入力の新しい3件だけを出力する
:criterion: 標準出力の count=3 と backend=stub、および JSON の件数と全件が期待値と一致すること
```

```{test} 異常終了後に正常入力を取り込んで出力を置き換える
:id: TC_RECOVER
:checks: TS_OUTPUT
:covers: TV_STATE
:case_no: E2-02
:previous_run: 必須列エラー
:prior_output: 5件
:row_count: 3
:verifies: REQ_CSV_IMP, SP_RECOVER
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI と信号5件の既存出力を用意する
:input_note: Unit 列を欠く10行の CSV で異常終了させ、同じ出力先で正常入力を再実行する。
:stimulus: [[input_conditions()]]
:steps: 同じ出力先に対して取込を別プロセスで順に実行し、各回の終了コードと出力を確認する
:expected: 1回目は終了コード1で既存5件を保持し、2回目は終了コード0で正常入力の3件に全置換する
:criterion: 異常終了後に既存出力が変化せず、正常終了後の count が3で信号内容が正常入力と一致すること
```
