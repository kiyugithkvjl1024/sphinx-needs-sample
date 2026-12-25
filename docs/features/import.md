# E1　取込コマンドの実行（外部テスト仕様）

```{external_spec} 取込コマンドの実行
:id: TS_IMPORT
:layout: focus
:targets: REQ_CSV_IMP

特記のない限り上限は1,000行、バックエンドは Python スタブです。Windows ではバッチ経由、その他の環境では Python 本体を別プロセスで実行します。
```

## 行数上限の境界

```{test_view} 行数上限の境界
:id: TV_LIMIT
:layout: focus
:in_spec: TS_IMPORT
:viewpoint: boundary
:technique: boundary_value

上限直前と上限一致では、新規作成と既存5件の全置換をそれぞれ確認します。上限超過では既存の5件が保持されることを確認します。
```

**観点表**　{{ TV_LIMIT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_LIMIT)
:sort: case_no
:columns: case_no as "No.";row_count as "入力行数";prior_output as "既存出力"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_LIMIT)
:sort: case_no
:colwidths: 8,9,9,17,10,15,17,15
:columns: case_no as "No.";row_count as "入力行数";prior_output as "既存出力";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

## 必須列欠落時の保護

```{test_view} 必須列欠落時の保護
:id: TV_FAULT
:layout: focus
:in_spec: TS_IMPORT
:viewpoint: fault_response
:technique: equivalence_partition

行数は上限内に固定します。Unit 列の欠落により取込が中断し、既存の5件が維持されるかを確認します。
```

**観点表**　{{ TV_FAULT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_FAULT)
:sort: case_no
:columns: case_no as "No.";csv_columns as "CSV列";prior_output as "既存出力"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_FAULT)
:sort: case_no
:colwidths: 8,9,9,17,10,15,17,15
:columns: case_no as "No.";csv_columns as "CSV列";prior_output as "既存出力";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

## 起動と終了コードの伝達

```{test_view} 起動と終了コードの伝達
:id: TV_BATCH
:layout: focus
:in_spec: TS_IMPORT
:viewpoint: interaction
:technique: state_transition

Windows 専用です。同じバッチを上限設定 1000、続けて bad で起動し、正常・異常の終了コードを照合します。
```

**観点表**　{{ TV_BATCH }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_BATCH)
:sort: case_no
:columns: case_no as "No.";launcher as "起動経路";limit_value as "上限設定"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_BATCH)
:sort: case_no
:colwidths: 8,9,9,17,10,15,17,15
:columns: case_no as "No.";launcher as "起動経路";limit_value as "上限設定";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

## 入力ファイルの有無と読み取り

```{test_view} 入力ファイルの有無と読み取り
:id: TV_INPUT
:layout: focus
:in_spec: TS_IMPORT
:viewpoint: domain
:technique: equivalence_partition

拡張子が .txt でも、内容が正しい CSV なら取り込めます。ファイルがない場合と読み取れない場合は、標準エラーの種類と既存出力の保持を確認します。
```

**観点表**　{{ TV_INPUT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_INPUT)
:sort: case_no
:columns: case_no as "No.";file_state as "入力ファイル";prior_output as "既存出力"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_INPUT)
:sort: case_no
:colwidths: 8,13,9,16,10,14,16,14
:columns: case_no as "No.";file_state as "入力ファイル";prior_output as "既存出力";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

## CSV の行・セル・列の扱い

```{test_view} CSV の行・セル・列の扱い
:id: TV_CONTENT
:layout: focus
:in_spec: TS_IMPORT
:viewpoint: domain
:technique: equivalence_partition

ヘッダーのみなら0件です。各列の空セルや同名の信号はそのまま残し、列の順序や追加列にかかわらず列名で必須3列を取り出します。「入力と一致」はこの3列を入力順に全件照合することを表します。
```

**観点表**　{{ TV_CONTENT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_CONTENT)
:sort: case_no
:columns: case_no as "No.";csv_pattern as "CSVの内容";row_count as "入力行数"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_CONTENT)
:sort: case_no
:colwidths: 8,13,9,16,10,14,16,14
:columns: case_no as "No.";csv_pattern as "CSVの内容";row_count as "入力行数";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

## INI の不備と上限の最小値

```{test_view} INI の不備と上限の最小値
:id: TV_INI
:layout: focus
:in_spec: TS_IMPORT
:viewpoint: boundary
:technique: boundary_value

設定の不備と取込時の行数超過を区別します。上限を最小値の1に設定したときは、1行で成功し、2行で既存の5件を保持することを確認します。
```

**観点表**　{{ TV_INI }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_INI)
:sort: case_no
:columns: case_no as "No.";limit_value as "上限設定";row_count as "入力行数"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_INI)
:sort: case_no
:colwidths: 8,13,9,16,10,14,16,14
:columns: case_no as "No.";limit_value as "上限設定";row_count as "入力行数";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

## MATLAB 経由の取込

```{test_view} MATLAB 経由の取込
:id: TV_BACKEND
:layout: focus
:in_spec: TS_IMPORT
:viewpoint: interaction
:technique: equivalence_partition

MATLAB で同梱の importSignals.m を実行し、信号が1件でも配列を返すことを確認します。PATH 上に MATLAB がなければ未実施と記録します。
```

**観点表**　{{ TV_BACKEND }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_BACKEND)
:sort: case_no
:columns: case_no as "No.";backend_mode as "バックエンド";row_count as "入力行数"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_IMPORT,TV_BACKEND)
:sort: case_no
:colwidths: 8,13,9,16,10,14,16,14
:columns: case_no as "No.";backend_mode as "バックエンド";row_count as "入力行数";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

「空」は出力なしを表します。矢印の左が1回目、右が2回目の期待値です。

項目表の No. から手順と合否基準を開けます。判定は {doc}`../results` で確認できます。
