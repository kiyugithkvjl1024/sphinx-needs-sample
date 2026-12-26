# U2　ブロックの構築（単体テスト仕様）

```{unit_spec} ブロックの構築
:id: UT_MODEL
:layout: focus
:targets: REQ_MODEL

build_model を対象に、次の観点ごとにテスト項目を定めます。
```

## 演算子と端子順

```{test_view} 演算子と端子順
:id: TV_BLOCK
:layout: focus
:in_spec: UT_MODEL
:viewpoint: domain
:technique: equivalence_partition

build_model に左辺8、右辺2と各演算子を渡し、ブロックの型・定数・端子順・配置を比較します。
```

**観点表**　{{ TV_BLOCK }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
:columns: case_no as "No.";operator_name as "演算"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
:columns: case_no as "No.";operator_name as "演算";input_note as "補足";exp_block as "演算ブロック";exp_values as "定数 A・B";exp_wires as "接続";exp_layout as "座標"
```

項目 No. から詳細へ進めます。実行した環境と判定は {doc}`../results` に記載します。
