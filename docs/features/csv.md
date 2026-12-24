# U2　CSV の列と文字コードの読取（単体テスト仕様）

```{unit_spec} CSV の列と文字コードの読取
:id: UT_CSV
:layout: focus
:targets: REQ_CSV_IMP

UTF-8 の CSV から信号を読み取ります。各入力には信号を1件用意します。
```

## BOM と必須列

```{test_view} BOM と必須列
:id: TV_DOMAIN
:layout: focus
:in_spec: UT_CSV
:viewpoint: domain
:technique: decision_table

BOM が先頭の列名に影響しないか、また BOM の有無にかかわらず Unit 列の欠落を検出できるかを確認します。2つの観点の全組み合わせを対象とします。
```

**観点表**　{{ TV_DOMAIN }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_CSV,TV_DOMAIN)
:sort: case_no
:columns: case_no as "No.";csv_bom as "BOM";csv_columns as "CSV列"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_CSV,TV_DOMAIN)
:sort: case_no
:colwidths: 9,10,11,25,20,25
:columns: case_no as "No.";csv_bom as "BOM";csv_columns as "CSV列";input_note as "補足";exp_rows as "読取結果";exp_error as "例外"
```

項目表の No. から手順と合否基準を開けます。判定は {doc}`../results` で確認できます。
