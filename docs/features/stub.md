# U3　スタブの JSON 応答（単体テスト仕様）

```{unit_spec} スタブの JSON 応答
:id: UT_STUB
:targets: REQ_CSV_IMP

Python スタブに要求 JSON を渡し、信号数と応答配列が維持されることを確認します。
```

## 信号数と配列の形

```{test_view} 信号数と配列の形
:id: TV_STUB
:in_spec: UT_STUB
:viewpoint: boundary
:technique: boundary_value

0件、1件、複数件の代表値を選びます。信号数で配列の形が決まるため、1件と空配列のように両立しない組み合わせは作りません。
```

**観点表**　{{ TV_STUB }}

```{needtable}
:filter-func: matrix.select(UT_STUB,TV_STUB)
:sort: case_no
:columns: case_no as "No.";signal_count as "信号数";payload as "配列の形"
```

## 項目表

各 No. の詳細手順と合否基準は {doc}`../items`、実行時の判定は {doc}`../results` に記録します。

```{needtable}
:filter-func: matrix.select(UT_STUB)
:sort: case_no
:columns: case_no as "No.";stimulus as "入力・テスト条件";expected as "期待値"
```
