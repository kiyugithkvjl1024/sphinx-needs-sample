# E2　JSON 出力の更新と復帰（外部テスト仕様）

```{external_spec} JSON 出力の更新と復帰
:id: TS_OUTPUT
:layout: focus
:targets: REQ_CSV_IMP

既存の5件を正常入力の3件で置き換えます。異常終了を挟んでも、同じ出力先に対して再実行できるかを確認します。
```

## 直前の処理と出力の更新

```{test_view} 直前の処理と出力の更新
:id: TV_STATE
:layout: focus
:in_spec: TS_OUTPUT
:viewpoint: state
:technique: state_transition

出力先と件数を固定し、正常入力を直接処理する場合と、必須列エラーの後に処理する場合を比較します。
```

**観点表**　{{ TV_STATE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_OUTPUT,TV_STATE)
:sort: case_no
:columns: case_no as "No.";previous_run as "直前の処理";prior_output as "既存出力";row_count as "入力行数"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_OUTPUT,TV_STATE)
:sort: case_no
:colwidths: 9,13,12,11,24,31
:columns: case_no as "No.";previous_run as "直前の処理";prior_output as "既存出力";row_count as "入力行数";input_note as "補足";expected as "期待値"
```

項目表の No. から手順と合否基準を開けます。判定は {doc}`../results` で確認できます。
