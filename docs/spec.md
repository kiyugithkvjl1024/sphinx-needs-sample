# 信号定義 CSV 取込の要求とテスト仕様

## 要求・仕様・設計・実装

```{req} 有効な信号定義を安全にデータディクショナリへ取り込む
:id: REQ_CSV_IMP

利用者は、1,000 行を上限とする信号定義 CSV を対象の Simulink データディクショナリへ取り込めること。
必須情報の欠落や上限超過を識別でき、既存定義を維持したまま中断できること。
中断後は、同じセッションで正常な入力を再処理できること。
```

```{spec} CSV 取込の公開関数と入出力
:id: SP_CSV
:specifies: REQ_CSV_IMP

インポート関数 `importSignalCsv(csvPath, slddPath)` は、ヘッダ行を除く
データ行が 1,000 行以下の有効な CSV を `.sldd` へ反映し、反映件数を返す。
必須列（Name, DataType, Unit）が欠けていれば `Tool:CsvMissingColumn`、
必須列がそろっていても 1,001 行以上なら `Tool:CsvRowLimitExceeded` の例外を送出する。
いずれも `.sldd` を変更せずに中断し、同じセッションで次の正常な CSV を取り込めること。
```

```{design} 列検証・件数判定・保存を順に実行する
:id: DS_CSV
:designs: SP_CSV

`validateColumns(names)` は列名の文字列配列を取り、`Name`、`DataType`、`Unit` がそろえば正常終了する。
欠落があれば `Tool:CsvMissingColumn` を送出する。
公開関数は列検証と行数判定を先に済ませ、両方を通過した場合にディクショナリを開いて追記する。
変更は一括で保存し、関数終了時にハンドルを閉じる。検証用データは呼び出しごとのローカル変数で管理する。
```

```{impl} MATLAB 関数の実装単位
:id: IMP_CSV
:implements: DS_CSV

公開関数 `importSignalCsv` が CSV 読込、検証関数の呼び出し、保存を担当する。
`validateColumns` は単体で呼び出せる独立した関数とする。
この項目はサンプル上の構成を示す実装記録で、対応する MATLAB コードは架空のものとする。
```

## 単体テスト仕様

```{unit_spec} 列検証関数の単体テスト
:id: UT_COLUMNS
:targets: REQ_CSV_IMP

{need}`DS_CSV` の列検証関数に列名を渡し、正常入力と必須列欠落を区別できることを確認する。
```

### 単体テストの観点と項目

```{test_view} 列検証関数の正常入力と必須列欠落を判定する
:id: TV_DOMAIN
:in_spec: UT_COLUMNS
:viewpoint: domain
:technique: equivalence_partition

{need}`DS_CSV` の内部関数 `validateColumns` を直接呼び出し、必須列がそろう入力と
`Unit` 列が欠ける入力の判定を確認する。
```

```{test} 必須3列がそろった列名配列を受理する
:id: TC_COL_VALID
:checks: UT_COLUMNS
:covers: TV_DOMAIN
:verifies: DS_CSV
:item: valid
:template: case
:pre: MATLAB R2024b で validateColumns を直接呼び出せる
:stimulus: 列名の文字列配列 ["Name", "DataType", "Unit"]
:steps: 配列を引数に validateColumns を1回呼ぶ
:expected: 関数が正常終了する
:criterion: 例外が送出されないこと
```

```{test} Unit 列が欠けた列名配列を拒否する
:id: TC_COL_MISSING
:checks: UT_COLUMNS
:covers: TV_DOMAIN
:verifies: DS_CSV
:item: missing_unit
:template: case
:pre: MATLAB R2024b で validateColumns を直接呼び出せる
:stimulus: 列名の文字列配列 ["Name", "DataType"]
:steps: 配列を引数に validateColumns を1回呼び、例外 ID を取得する
:expected: Tool:CsvMissingColumn を送出する
:criterion: 例外 ID が期待値と完全一致すること
```

## 外部テスト仕様

```{external_spec} CSV 取込の外部テスト
:id: TS_IMPORT
:targets: REQ_CSV_IMP

{need}`SP_CSV` の公開関数を通じて、行数上限、異常時の保護、エラー後の復帰を確認する。
```

### 外部テストの共通条件

共通条件はツール版 v1.4.0、仕様版 S3、MATLAB R2024b と Windows 11 の組み合わせです。
基準のデータディクショナリ（`.sldd`）は空、または既知の定義5件を含むものを用意します。
正常入力は必須列 `Name`、`DataType`、`Unit` を含み、名前の重複や既存定義との衝突がないものを使います。
各テスト項目で一時フォルダへ基準 `.sldd` をコピーし、単独で実行します。
実行後にファイルを開き直し、名前・型・単位を比較します。
前提ファイルの配置に失敗した場合は中止し、一時フォルダを再作成してやり直します。

### 外部テストの観点

```{test_view} データ行数の上限境界（直前・一致・直後）を識別する
:id: TV_LIMIT
:in_spec: TS_IMPORT
:viewpoint: boundary
:technique: boundary_value

{need}`SP_CSV` の公開関数を呼び出す。
ヘッダを除いたデータ行数が 999・1,000・1,001 行の 3 点で受理／拒否の切替を確認する。
```

```{test_view} 必須列欠落の不正CSVで既存データを壊さず中断する
:id: TV_FAULT
:in_spec: TS_IMPORT
:viewpoint: fault_response
:technique: equivalence_partition

{need}`SP_CSV` の公開関数を呼び出す。
必須列が欠けた CSV を渡したときにエラーを返し、対象 `.sldd` が変更されないことを確認する。
```

```{test_view} エラー中断後に正常CSVで再インポートし復帰できる
:id: TV_STATE
:in_spec: TS_IMPORT
:viewpoint: state
:technique: state_transition

{need}`SP_CSV` の公開関数を呼び出す。
異常終了時にセッションロックや一時キャッシュが残留せず、次の正常実行が成功することを確認する。
```

### 外部テスト項目

```{test} 上限直前（999行）のCSVを正常に取り込む
:id: TC_ROWS_999
:checks: TS_IMPORT
:covers: TV_LIMIT
:verifies: SP_CSV
:item: before
:template: case
:pre: 共通条件で空の基準 `.sldd` を用意
:stimulus: 必須3列を満たすデータ999行の CSV を指定
:steps: `importSignalCsv` を実行し戻り値と `.sldd` 内の定義件数を取得
:expected: エラーなしで終了し、戻り値と `.sldd` 内件数がともに 999
:criterion: 反映件数と総件数が期待値と一致し、保存された名前・型・単位が入力と完全一致すること
```

```{test} 上限ちょうど（1,000行）のCSVを正常に取り込む
:id: TC_ROWS_1000
:checks: TS_IMPORT
:covers: TV_LIMIT
:verifies: SP_CSV
:item: at
:template: case
:pre: 共通条件で空の基準 `.sldd` を用意
:stimulus: 必須3列を満たすデータ1,000行の CSV を指定
:steps: `importSignalCsv` を実行し戻り値と `.sldd` 内の定義件数を取得
:expected: エラーなしで終了し、戻り値と `.sldd` 内件数がともに 1,000
:criterion: 反映件数と総件数が期待値と一致し、保存された名前・型・単位が入力と完全一致すること
```

```{test} 上限超過（1,001行）のCSVを拒否し反映しない
:id: TC_ROWS_1001
:checks: TS_IMPORT
:covers: TV_LIMIT
:verifies: SP_CSV
:item: after
:template: case
:pre: 共通条件で既存定義 5 件を含む基準 `.sldd` を用意
:stimulus: 必須3列を満たすデータ1,001行の CSV を指定
:steps: `importSignalCsv` を実行し例外 ID と実行後の `.sldd` 内容を比較
:expected: 例外 `Tool:CsvRowLimitExceeded` を送出し、`.sldd` は既存 5 件のまま不変
:criterion: 例外 ID が一致し、実行前後で `.sldd` のエントリ集合に差分がないこと
```

```{test} 必須列 Unit 欠落のCSVで原状を維持して中断する
:id: TC_MISSING_COL
:checks: TS_IMPORT
:covers: TV_FAULT
:verifies: SP_CSV
:item: missing_col
:template: case
:pre: 共通条件で既存定義 5 件を含む基準 `.sldd` を用意
:stimulus: `Unit` 列を欠いたデータ 10 行の CSV を指定
:steps: `importSignalCsv` を実行し例外 ID と実行後の `.sldd` 内容を比較
:expected: 例外 `Tool:CsvMissingColumn` を送出し、`.sldd` は既存 5 件のまま不変
:criterion: 例外 ID が一致し、実行前後で `.sldd` のエントリ集合に差分がないこと
```

```{test} エラー中断の直後に正常CSVを取り込んで復帰する
:id: TC_RECOVER
:checks: TS_IMPORT
:covers: TV_STATE
:verifies: SP_CSV
:item: recover
:template: case
:pre: 共通条件で既存定義 5 件の `.sldd` に対し、`TC_MISSING_COL` 相当の異常実行を1回行う
:stimulus: 同一 MATLAB セッションのまま、正常なデータ 3 行の CSV を指定
:steps: 再度 `importSignalCsv` を実行し戻り値と `.sldd` 内の定義を確認
:expected: ロックエラー等が出ず正常終了し、3 件が反映される（計 8 件）
:criterion: エラーなしで終了し、戻り値が 3 で、追加 3 件と既存 5 件の名前・型・単位がすべて期待値と一致すること
```
