# E1　取込コマンドの実行（外部テスト仕様）

```{external_spec} 取込コマンドの実行
:id: TS_IMPORT
:layout: focus
:targets: REQ_CSV_IMP

上限は1,000行、バックエンドは Python スタブです。Windows ではバッチ経由、その他の環境では Python 本体を別プロセスで実行します。
```

## 行数上限の境界

```{test_view} 行数上限の境界
:id: TV_LIMIT
:layout: focus
:in_spec: TS_IMPORT
:viewpoint: boundary
:technique: boundary_value

上限直前と上限一致では新規作成を、上限超過では既存出力を保護する動作を確認します。正常時の既存出力の置換は、出力更新の仕様で扱います。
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

「空」は出力なしを表します。矢印の左が1回目、右が2回目の期待値です。

項目表の No. から手順と合否基準を開けます。判定は {doc}`../results` で確認できます。
