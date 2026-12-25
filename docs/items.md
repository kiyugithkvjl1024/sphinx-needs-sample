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
:exp_input: INI基準
:exp_output: INI基準
:exp_limit: 1000
:exp_backend: stub
:exp_error: なし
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
:exp_input: 対象外
:exp_output: 対象外
:exp_limit: 対象外
:exp_backend: 対象外
:exp_error: ConfigError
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
:exp_rows: 入力と一致（1件）
:exp_error: なし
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
:exp_rows: 入力と一致（1件）
:exp_error: なし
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
:exp_rows: 対象外
:exp_error: CsvMissingColumn: Unit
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
:exp_rows: 対象外
:exp_error: CsvMissingColumn: Unit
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
:exp_count: 0
:exp_signals: 入力順に全件一致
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
:exp_count: 1
:exp_signals: 入力順に全件一致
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
:exp_count: 3
:exp_signals: 入力順に全件一致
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
:exp_exit: 0
:exp_stdout: count=999 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（999件）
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
:exp_exit: 0
:exp_stdout: count=1000 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1000件）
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
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: CsvRowLimitExceeded
:exp_json: バイト単位で保持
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
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: CsvMissingColumn
:exp_json: バイト単位で保持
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
:exp_exit: 0 → 1
:exp_stdout: count=1 backend=stub → 空
:exp_stderr: 空 → ConfigError
:exp_json: 入力と一致（1件） → バイト単位で保持
:criterion: 終了コードと出力が契約に一致し、不正な設定で既存出力をバイト単位で保持すること
```

```{test} 999行の CSV で既存出力を全置換する
:id: TC_ROWS_999_EXISTING
:checks: TS_IMPORT
:covers: TV_LIMIT
:case_no: E1-06
:row_count: 999
:prior_output: 5件
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力先に信号5件の JSON を配置する
:input_note: 必須3列を備えた999行の CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=999 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（999件）
:criterion: 終了コードと標準出力が期待値と一致し、既存の5件を入力の全件で置き換えること
```

```{test} 1,000行の CSV で既存出力を全置換する
:id: TC_ROWS_1000_EXISTING
:checks: TS_IMPORT
:covers: TV_LIMIT
:case_no: E1-07
:row_count: 1000
:prior_output: 5件
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力先に信号5件の JSON を配置する
:input_note: 必須3列を備えた1,000行の CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1000 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1000件）
:criterion: 終了コードと標準出力が期待値と一致し、既存の5件を入力の全件で置き換えること
```

```{test} 存在しない入力ファイルを指定する
:id: TC_INPUT_MISSING
:checks: TS_IMPORT
:covers: TV_INPUT
:case_no: E1-08
:file_state: なし
:prior_output: 5件
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力先に信号5件の JSON を配置する
:input_note: INI の入力先にファイルを置かずに取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: ENOENT
:exp_json: バイト単位で保持
:criterion: 終了コードとエラーの種類が期待値と一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} 拡張子が .txt の CSV を読み込む
:id: TC_INPUT_TXT
:checks: TS_IMPORT
:covers: TV_INPUT
:case_no: E1-09
:file_state: 異拡張子
:prior_output: なし
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 必須3列と信号1件を備えた CSV を .txt として保存し、入力先に指定する。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の件数と全信号が入力と一致すること
```

```{test} 読み取り権限のない入力を指定する
:id: TC_INPUT_DENIED
:checks: TS_IMPORT
:covers: TV_INPUT
:case_no: E1-10
:file_state: 読取不可
:prior_output: 5件
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力先に信号5件の JSON を配置する
:input_note: 一時領域に信号1件の CSV を配置し、実行ユーザーの読み取りを拒否する。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: EACCES
:exp_json: バイト単位で保持
:criterion: 終了コードとエラーの種類が期待値と一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} 必須列のヘッダーだけの CSV を取り込む
:id: TC_CSV_HEADER
:checks: TS_IMPORT
:covers: TV_CONTENT
:case_no: E1-11
:csv_pattern: ヘッダーのみ
:row_count: 0
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 必須3列をヘッダーに記載し、データ行を置かない。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=0 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（0件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の count が0で、signals が空配列であること
```

```{test} Name の空セルを保持する
:id: TC_CSV_EMPTY_NAME
:checks: TS_IMPORT
:covers: TV_CONTENT
:case_no: E1-12
:csv_pattern: Name空
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 信号1件の Name を空セルにして取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の Name が空文字で、ほかの列の値が入力と一致すること
```

```{test} DataType の空セルを保持する
:id: TC_CSV_EMPTY_TYPE
:checks: TS_IMPORT
:covers: TV_CONTENT
:case_no: E1-13
:csv_pattern: DataType空
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 信号1件の DataType を空セルにして取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の DataType が空文字で、ほかの列の値が入力と一致すること
```

```{test} Unit の空セルを保持する
:id: TC_CSV_EMPTY_UNIT
:checks: TS_IMPORT
:covers: TV_CONTENT
:case_no: E1-14
:csv_pattern: Unit空
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 信号1件の Unit を空セルにして取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の Unit が空文字で、ほかの列の値が入力と一致すること
```

```{test} Name が重複する信号を両方保持する
:id: TC_CSV_DUP_NAME
:checks: TS_IMPORT
:covers: TV_CONTENT
:case_no: E1-15
:csv_pattern: Name重複
:row_count: 2
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: Name が同じで、ほかの列に異なる値を持つ2件を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=2 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（2件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の件数が2で、2件とも各列の値と入力順を保持すること
```

```{test} 追加した Comment 列を出力から除く
:id: TC_CSV_EXTRA
:checks: TS_IMPORT
:covers: TV_CONTENT
:case_no: E1-16
:csv_pattern: Comment列追加
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 必須3列に値の入った Comment 列を加え、信号1件を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の信号に必須3列の値がそろい、Comment が含まれないこと
```

```{test} 必須列の順序を変えて取り込む
:id: TC_CSV_ORDER
:checks: TS_IMPORT
:covers: TV_CONTENT
:case_no: E1-17
:csv_pattern: 列順変更
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 列順が Unit、Name、DataType の CSV から信号1件を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の信号1件の各値が列名に対応し、入力値と一致すること
```

```{test} 上限0を設定不正として扱う
:id: TC_LIMIT_ZERO
:checks: TS_IMPORT
:covers: TV_INI
:case_no: E1-18
:limit_value: 0
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 信号1件の正常な CSV と信号5件の既存出力を用意する
:input_note: max_rows に 0 を指定した INI を読み込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: ConfigError
:exp_json: バイト単位で保持
:criterion: 終了コードとエラーの種類が期待値と一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} 負の上限を設定不正として扱う
:id: TC_LIMIT_NEGATIVE
:checks: TS_IMPORT
:covers: TV_INI
:case_no: E1-19
:limit_value: -1
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 信号1件の正常な CSV と信号5件の既存出力を用意する
:input_note: max_rows に -1 を指定した INI を読み込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: ConfigError
:exp_json: バイト単位で保持
:criterion: 終了コードとエラーの種類が期待値と一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} 整数に変換できない上限を設定不正として扱う
:id: TC_LIMIT_TEXT
:checks: TS_IMPORT
:covers: TV_INI
:case_no: E1-20
:limit_value: ten
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 信号1件の正常な CSV と信号5件の既存出力を用意する
:input_note: max_rows に ten を指定した INI を読み込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: ConfigError
:exp_json: バイト単位で保持
:criterion: 終了コードとエラーの種類が期待値と一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} 指定した INI が無い場合は設定不正として扱う
:id: TC_INI_MISSING
:checks: TS_IMPORT
:covers: TV_INI
:case_no: E1-21
:limit_value: INIなし
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: 信号1件の正常な CSV と信号5件の既存出力を用意する
:input_note: 存在しない INI を --config で指定する。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: ConfigError
:exp_json: バイト単位で保持
:criterion: 終了コードとエラーの種類が期待値と一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} 下限の設定値1で1行を取り込む
:id: TC_LIMIT_ONE
:checks: TS_IMPORT
:covers: TV_INI
:case_no: E1-22
:limit_value: 1
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: バックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: max_rows を1として、必須列と信号1件を備えた CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の件数と全信号が入力と一致すること
```

```{test} 上限1で2行を指定すると拒否する
:id: TC_LIMIT_ONE_OVER
:checks: TS_IMPORT
:covers: TV_INI
:case_no: E1-23
:limit_value: 1
:row_count: 2
:verifies: SP_CSV
:template: case
:pre: バックエンド stub を指定した INI と信号5件の既存出力を用意する
:input_note: max_rows を1として、必須列と信号2件を備えた CSV を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: CsvRowLimitExceeded
:exp_json: バイト単位で保持
:criterion: 終了コードとエラーの種類が期待値と一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} MATLAB バックエンドの応答を出力する
:id: TC_MATLAB
:checks: TS_IMPORT
:covers: TV_BACKEND
:case_no: E1-24
:backend_mode: matlab
:row_count: 1
:verifies: SP_CSV
:template: case
:pre: PATH 上で MATLAB を起動できる環境と INI を用意する。出力ファイルは未作成とする
:input_note: backend=matlab で信号1件を取り込み、同梱の MATLAB スタブを呼び出す。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=matlab
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、JSON の件数と全信号が入力と一致すること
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
:exp_exit: 0
:exp_stdout: count=3 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（3件）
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
:exp_exit: 1 → 0
:exp_stdout: 空 → count=3 backend=stub
:exp_stderr: CsvMissingColumn → 空
:exp_json: バイト単位で保持 → 入力と一致（3件）
:criterion: 異常終了後に既存出力が変化せず、正常終了後の count が3で信号内容が正常入力と一致すること
```

```{test} 出力先のフォルダが無い場合に新規作成する
:id: TC_OUTPUT_CREATE
:checks: TS_OUTPUT
:covers: TV_DEST
:case_no: E2-03
:output_dir: 新規作成可
:prior_output: なし
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 作成権限のある親の下に存在しないフォルダを出力先に指定し、信号1件を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 0
:exp_stdout: count=1 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1件）
:criterion: 終了コードと標準出力が期待値と一致し、指定先のフォルダと入力に一致する JSON が作成されること
```

```{test} 出力先のフォルダに書き込めないときに既存出力を保持する
:id: TC_OUTPUT_DENIED
:checks: TS_OUTPUT
:covers: TV_DEST
:case_no: E2-04
:output_dir: 書込不可
:prior_output: 5件
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力先に信号5件の JSON を配置する
:input_note: 信号5件の出力先フォルダへの書き込みを拒否し、信号1件を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: EACCES
:exp_json: バイト単位で保持
:criterion: 終了コードとエラーの種類が期待値と一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} 出力先のフォルダを作成できない場合は中断する
:id: TC_OUTPUT_PARENT_DENIED
:checks: TS_OUTPUT
:covers: TV_DEST
:case_no: E2-05
:output_dir: 新規作成不可
:prior_output: なし
:verifies: SP_CSV
:template: case
:pre: 上限1,000とバックエンド stub を指定した INI を用意する。出力ファイルは未作成とする
:input_note: 書き込みを拒否した親の下に存在しないフォルダを出力先に指定し、信号1件を取り込む。
:stimulus: [[input_conditions()]]
:steps: 取込を別プロセスで実行し、終了コード、標準出力、標準エラー出力、出力ファイルを確認する
:exp_exit: 1
:exp_stdout: 空
:exp_stderr: EACCES
:exp_json: 未作成
:criterion: 終了コードとエラーの種類が期待値と一致し、出力先フォルダも出力ファイルも作成されないこと
```
