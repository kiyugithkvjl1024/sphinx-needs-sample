# U2　CSV の列と文字コードの読取（単体テスト仕様）

```{unit_spec} CSV の列と文字コードの読取
:id: UT_CSV
:targets: REQ_CSV_IMP

UTF-8 の CSV から信号を読み取ります。各入力には信号を1件用意します。
```

## BOM と必須列

```{test_view} BOM と必須列
:id: TV_DOMAIN
:in_spec: UT_CSV
:viewpoint: domain
:technique: decision_table

BOM が先頭の列名に影響しないか、Unit 列の欠落をどちらの符号化でも検出するかを確認します。2つの観点の全組み合わせを使います。
```

**観点表**　{{ TV_DOMAIN }}

```{needtable}
:filter-func: matrix.select(UT_CSV,TV_DOMAIN)
:sort: case_no
:columns: case_no as "No.";csv_bom as "BOM";csv_columns as "CSV列"
```

## 項目表

各 No. の詳細手順と合否基準は {doc}`../items`、実行時の判定は {doc}`../results` に記録します。

```{needtable}
:filter-func: matrix.select(UT_CSV)
:sort: case_no
:columns: case_no as "No.";stimulus as "入力・テスト条件";expected as "期待値"
```
