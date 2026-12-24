# 信号定義 CSV 取込の要求とテスト仕様

## 要求・仕様・設計・実装

```{req} CSV の信号定義を上限付きで JSON に取り込む
:id: REQ_CSV_IMP

利用者は、設定された行数上限内の信号定義を CSV から JSON へ取り込めること。
必須列の欠落や行数超過を識別でき、既存出力を維持したまま中断できること。
中断後も、次回の正常入力を処理できること。
```

```{spec} 取込コマンドと入出力の契約
:id: SP_CSV
:specifies: REQ_CSV_IMP

Windows では `tool/run.bat` から起動する。Python の入口は
`python tool/main.py [--config PATH]` とし、引数を省略したときは `main.py` と同じ場所の `config.ini` を読む。

`[import]` の初期値は `input=signals.csv`、`output=output/signals.json`、
`max_rows=1000`、`backend=stub` とする。相対パスは INI ファイルを置いたディレクトリを起点にする。
`max_rows` は 1 から 1,000 までの整数とする。
入力は UTF-8（BOM 付きも可）の CSV で、`Name`、`DataType`、`Unit` を必須列とする。
ヘッダーを除くデータ行数が `max_rows` 以下であれば、
件数を `count`、各信号の `Name`、`DataType`、`Unit` を持つ全件の配列を `signals` に格納する。
1件の場合の出力例は `{"count": 1, "signals": [{"Name": "信号_1", "DataType": "double", "Unit": "V"}]}`
とする。既存の JSON があれば全体を置き換える。

成功時は終了コード 0 を返し、Python スタブ利用時は標準出力に `count=N` と `backend=stub` を出す。
設定不正、必須列欠落、上限超過は、それぞれ `ConfigError`、`CsvMissingColumn`、
`CsvRowLimitExceeded` を標準エラー出力に示す。終了コードは 1 とし、既存の JSON は維持する。

`backend=stub` は Python スタブを使う。`backend=matlab` は `matlab -batch` で同梱の MATLAB スタブを起動する。
出力先は JSON とし、Simulink データディクショナリ（`.sldd`）への書き込みは対象外とする。
```

```{spec} 異常終了後に再実行し、正常入力で出力を全置換する
:id: SP_RECOVER
:specifies: REQ_CSV_IMP

必須列を欠く入力による異常終了後も、同じ出力先に対して正常入力で取込を再実行できること。
異常終了時は既存出力を保持し、次の正常終了時は新しい入力だけで出力を全置換する。
既存5件に対して正常な3行を再入力すると、出力の `count` は3となり、`signals` には新しい3件だけが含まれる。
```

```{design} 起動経路と INI を基準にした設定解決
:id: DS_CSV
:designs: SP_CSV
:design_test: required
:test_reason: 起動元と INI 相対パスの組み合わせ、設定値の型は設定読込の単体テストに絞って確認する。

バッチから Python の入口を引数付きで起動し、子プロセスの終了コードを伝える。
`load_config` は INI の配置先を基準に入出力パスを解決し、上限を整数へ変換して範囲を検査する。
バックエンドは設定に従って選び、`{"signals": [...]}` の要求 JSON と
`count`、`signals` を含む応答 JSON で受け渡しする。
```

```{design} 検証後に出力ファイルを一度で置き換える
:id: DS_SAVE
:designs: SP_RECOVER
:design_test: optional
:test_reason: 出力の保持と正常な再実行による復帰は、外部テストでファイルを直接観測して確認できる。

`read_signals` で必須列と行数を検査し、バックエンド応答の件数と内容を確認する。
検証を終えたら、出力先と同じディレクトリに一時ファイルを書き、閉じてから既存出力を置き換える。
入力や応答の検証で失敗した場合は置換に進まない。
```

```{impl} Windows 起動バッチ
:id: IMP_BATCH
:implements: DS_CSV

{download}`tool/run.bat <../tool/run.bat>` から Python の入口を呼び、終了コードを呼び出し元へ伝える。
```

```{impl} Python の取込入口・CSV 検証・出力更新
:id: IMP_PY
:implements: DS_SAVE

{download}`tool/main.py <../tool/main.py>` に CLI、設定読込、列と行数の検証、バックエンド選択、出力処理を置く。
```

```{impl} 既定の取込設定
:id: IMP_INI
:implements: DS_CSV

{download}`tool/config.ini <../tool/config.ini>` に入出力パス、件数上限、バックエンドを定義する。
既定の入力には、{download}`tool/signals.csv <../tool/signals.csv>` の信号定義を使う。
取込時のパス解決と設定値の検証は Python の `load_config` が行う。
```

```{impl} Python と MATLAB のバックエンドスタブ
:id: IMP_MATLAB
:implements: DS_CSV

{download}`tool/matlab_stub.py <../tool/matlab_stub.py>` の `import_signals(request_path, response_path)` と
{download}`tool/importSignals.m <../tool/importSignals.m>` の `importSignals(requestPath, responsePath)`
が要求 JSON と応答 JSON の契約を共有する。
```

## 単体テスト仕様

```{unit_spec} CSV 検証・設定読込・バックエンド契約の単体テスト
:id: UT_IMPORT
:targets: REQ_CSV_IMP

Python の各関数を直接呼び、CSV の入力区分、INI の設定値とパス解決、バックエンドの入出力を確認する。
```

### 単体テストの観点

```{test_view} CSV の入力区分
:id: TV_DOMAIN
:in_spec: UT_IMPORT
:viewpoint: domain
:technique: equivalence_partition

必須列を備えた BOM 付き CSV と、Unit 列が欠けた CSV の扱いを確認する。
```

```{test_view} INI の設定値とパスの組み合わせ
:id: TV_CONFIG
:in_spec: UT_IMPORT
:viewpoint: interaction
:technique: equivalence_partition

相対パスの基準と行数上限の型を確認し、不正な上限を検出する。
```

```{test_view} 信号1件のバックエンド契約
:id: TV_STUB
:in_spec: UT_IMPORT
:viewpoint: boundary
:technique: boundary_value

要求 JSON の信号が1件の場合に、件数と配列を応答 JSON で保持することを確認する。
```

### 単体テスト項目

```{test} UTF-8 BOM 付きの有効な CSV を受理する
:id: TC_COL_VALID
:checks: UT_IMPORT
:covers: TV_DOMAIN
:verifies: IMP_PY
:item: valid
:template: case
:pre: 一時ディレクトリと正の行数上限を用意する
:stimulus: UTF-8 BOM 付きで、必須3列と信号1件を含む CSV
:steps: CSV パスと上限を指定し、read_signals を呼ぶ
:expected: 先頭の必須列 Name を認識して信号1件を返す
:criterion: 件数が1で、Name、DataType、Unit が入力とすべて一致すること
```

```{test} Unit 列が欠けた CSV を拒否する
:id: TC_COL_MISSING
:checks: UT_IMPORT
:covers: TV_DOMAIN
:verifies: IMP_PY
:item: missing_unit
:template: case
:pre: 一時ディレクトリと正の行数上限を用意する
:stimulus: Name と DataType を含み、Unit が欠けた CSV
:steps: CSV パスと上限を指定して read_signals を呼び、例外を確認する
:expected: CsvMissingColumn が発生する
:criterion: 例外が必須列欠落を示すこと
```

```{test} 行数上限を整数として読み、INI を基準に相対パスを解決する
:id: TC_INI
:checks: UT_IMPORT
:covers: TV_CONFIG
:verifies: IMP_INI, DS_CSV
:item: relative
:template: case
:pre: カレントディレクトリと別のディレクトリへテスト用 INI を置く
:stimulus: 入出力に相対パス、上限に正の整数、バックエンドに stub を設定した INI
:steps: load_config に INI パスを渡し、入出力パス、行数上限とバックエンドを確認する
:expected: 入出力パスは INI のディレクトリから解決され、上限は整数になる
:criterion: 入出力パス、上限の値と型、バックエンドが設定と一致すること
```

```{test} 不正な行数上限を拒否する
:id: TC_INI_BAD
:checks: UT_IMPORT
:covers: TV_CONFIG
:verifies: IMP_INI
:item: invalid_limit
:template: case
:pre: 行数上限以外は有効なテスト用 INI を用意する
:stimulus: max_rows に正の整数として解釈できない値を設定する
:steps: load_config に INI パスを渡し、例外を確認する
:expected: ConfigError が発生する
:criterion: 例外が不正な設定を示すこと
```

```{test} Python スタブが1件の要求 JSON を応答へ反映する
:id: TC_STUB
:checks: UT_IMPORT
:covers: TV_STUB
:verifies: IMP_MATLAB
:item: single
:template: case
:pre: 一時ディレクトリに要求パスと応答パスを用意する
:stimulus: signals に Name、DataType、Unit を持つ信号1件を含む JSON
:steps: import_signals に要求パスと応答パスを渡し、応答 JSON を読む
:expected: 応答の count が1で、signals に要求と同じ信号が1件含まれる
:criterion: 応答の件数と信号の値が要求と完全一致すること
```

## 外部テスト仕様

```{external_spec} CSV 取込コマンドの外部テスト
:id: TS_IMPORT
:targets: REQ_CSV_IMP

{need}`SP_CSV` のコマンドを別プロセスで起動し、終了コード、標準出力・標準エラー出力、出力ファイルを確認する。
外部テストはコマンド利用者が観測できる仕様を検証対象にする。復帰では要求と復帰仕様、Windows バッチでは起動実装とコマンド仕様の両方に対応付ける。
```

### 外部テストの共通条件

バックエンドは `stub`、行数上限は 1,000 とする。Windows ではバッチ、Linux ではバッチが起動する Python の入口を別プロセスで実行する。
各項目で独立した一時ディレクトリに CSV と INI を用意する。既存出力が必要な項目では、信号5件を含む JSON を実行前に用意する。
バッチ自体を確認する項目は Windows 上で実行する。

### 外部テストの観点

```{test_view} 行数上限の直前・一致・直後
:id: TV_LIMIT
:in_spec: TS_IMPORT
:viewpoint: boundary
:technique: boundary_value

ヘッダーを除く 999、1,000、1,001 行で受理と拒否の切替を確認する。
```

```{test_view} 必須列欠落時の異常応答
:id: TV_FAULT
:in_spec: TS_IMPORT
:viewpoint: fault_response
:technique: equivalence_partition

Unit 列が欠けた CSV の異常終了と既存出力の保持を確認する。
```

```{test_view} 異常終了後の再実行
:id: TV_STATE
:in_spec: TS_IMPORT
:viewpoint: state
:technique: state_transition

異常終了で既存出力を保持し、次の正常入力で既存出力を全置換するまでを確認する。
```

```{test_view} Windows バッチと Python の連携
:id: TV_BATCH
:in_spec: TS_IMPORT
:viewpoint: interaction
:technique: equivalence_partition

起動バッチからの正常終了と異常終了の伝達を確認する。
```

### 外部テスト項目

```{test} 999 行の CSV を取り込む
:id: TC_ROWS_999
:checks: TS_IMPORT
:covers: TV_LIMIT
:verifies: SP_CSV
:item: before
:template: case
:pre: 共通条件で入力 CSV と INI を用意する
:stimulus: 必須3列を備えたデータ999行の CSV
:steps: 取込を別プロセスで実行し、終了コード、標準出力、出力 JSON を確認する
:expected: 終了コード0、標準出力の count=999 と backend=stub、同件数の信号データが出力される
:criterion: 標準出力の件数とバックエンド、JSON の count と全件の信号データが期待値と一致すること
```

```{test} 1,000 行の CSV を取り込む
:id: TC_ROWS_1000
:checks: TS_IMPORT
:covers: TV_LIMIT
:verifies: SP_CSV
:item: at
:template: case
:pre: 共通条件で入力 CSV と INI を用意する
:stimulus: 必須3列を備えたデータ1,000行の CSV
:steps: 取込を別プロセスで実行し、終了コード、標準出力、出力 JSON を確認する
:expected: 終了コード0、標準出力の count=1000 と backend=stub、同件数の信号データが出力される
:criterion: 標準出力の件数とバックエンド、JSON の count と全件の信号データが期待値と一致すること
```

```{test} 上限を超える1,001行の CSV を拒否する
:id: TC_ROWS_1001
:checks: TS_IMPORT
:covers: TV_LIMIT
:verifies: SP_CSV
:item: after
:template: case
:pre: 共通条件で既存出力を用意する
:stimulus: 必須3列を備えたデータ1,001行の CSV
:steps: 取込を別プロセスで実行し、終了コード、標準エラー出力、出力ファイルを確認する
:expected: 終了コード1、標準エラー出力に CsvRowLimitExceeded、既存出力は不変
:criterion: 終了コードとエラー名が一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} Unit 列欠落時に既存出力を保持する
:id: TC_MISSING_COL
:checks: TS_IMPORT
:covers: TV_FAULT
:verifies: SP_CSV
:item: missing_col
:template: case
:pre: 共通条件で既存出力を用意する
:stimulus: Unit 列を欠いたデータ行を持つ CSV
:steps: 取込を別プロセスで実行し、終了コード、標準エラー出力、出力ファイルを確認する
:expected: 終了コード1、標準エラー出力に CsvMissingColumn、既存出力は不変
:criterion: 終了コードとエラー名が一致し、出力ファイルが実行前とバイト単位で一致すること
```

```{test} 異常終了の次に正常入力を取り込んで出力を置き換える
:id: TC_RECOVER
:checks: TS_IMPORT
:covers: TV_STATE
:verifies: REQ_CSV_IMP, SP_RECOVER
:item: recover
:template: case
:pre: 共通条件で既存5件を含む出力を用意する
:stimulus: Unit 列がない CSV を渡した後、必須3列を備えた正常な3行の CSV を渡す
:steps: 同じ出力先に対して取込を別プロセスで順に実行し、各回の終了コードと出力を読む
:expected: 1回目は終了コード1で既存5件を保持し、2回目は終了コード0で正常入力の3件に全置換する
:criterion: 異常実行後に既存出力が変化せず、正常実行後の count が3で信号内容が正常入力と一致すること
```

```{test} Windows バッチが正常・異常の終了コードを伝える
:id: TC_BATCH
:checks: TS_IMPORT
:covers: TV_BATCH
:verifies: IMP_BATCH, SP_CSV
:item: windows_launch
:template: case
:pre: Windows 上で run.bat を起動でき、信号1件を含む正常 CSV を用意する
:stimulus: 正常な設定と、max_rows=bad に変えた設定
:steps: cmd.exe から --config で設定を渡して実際の run.bat を起動し、正常時と設定変更後の終了コード・出力を確認する
:expected: 正常時は終了コード0と1件の JSON、設定変更後は終了コード1と ConfigError が得られ、JSON は不変
:criterion: 終了コードと出力が契約に一致し、不正な設定で既存出力をバイト単位で保持すること
```
