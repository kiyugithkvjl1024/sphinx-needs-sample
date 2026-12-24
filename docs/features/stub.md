# U3　スタブの JSON 応答（単体テスト仕様）

```{unit_spec} スタブの JSON 応答
:id: UT_STUB
:layout: focus
:targets: REQ_CSV_IMP

Python スタブに要求 JSON を渡し、信号数と配列の形が維持されることを確認します。
```

## 信号数と配列の形

```{test_view} 信号数と配列の形
:id: TV_STUB
:layout: focus
:in_spec: UT_STUB
:viewpoint: boundary
:technique: boundary_value

0件、1件、複数件の代表値を選びます。信号数によって配列の形が決まるため、1件と空配列のように両立しない組み合わせは設けません。
```

**観点表**　{{ TV_STUB }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_STUB,TV_STUB)
:sort: case_no
:columns: case_no as "No.";signal_count as "信号数";payload as "配列の形"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_STUB,TV_STUB)
:sort: case_no
:colwidths: 9,11,14,25,14,27
:columns: case_no as "No.";signal_count as "信号数";payload as "配列の形";input_note as "補足";exp_count as "count";exp_signals as "signals"
```

項目表の No. から手順と合否基準を開けます。判定は {doc}`../results` で確認できます。
