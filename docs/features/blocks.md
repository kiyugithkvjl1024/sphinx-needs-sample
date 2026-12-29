# U2　ブロックの構築（単体テスト仕様）

```{unit_spec} ブロックの構築
:id: UT_MODEL
:layout: focus
:targets: REQ_MODEL

モデル構築関数 `build_model` の単体テスト仕様である。
```

## 演算子と端子順

```{test_view} 演算子と端子順
:id: TV_BLOCK
:layout: focus
:in_spec: UT_MODEL
:viewpoint: domain
:technique: equivalence_partition

演算子ごとに、ブロックの種類、定数、端子順、配置を確認する。
```

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
```

対応する要求・仕様・設計・実装の定義は別文書（{doc}`../spec`）、実行環境と判定は別文書（{doc}`../results`）を参照する。
