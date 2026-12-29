# U2　ブロックの構築（単体テスト仕様）

::::{dropdown} 概要

対象要求: {need}`REQ_MODEL <REQ_MODEL>`。モデル構築関数 `build_model` の単体テスト仕様である。

:::{dropdown} UT_MODEL

```{unit_spec} ブロックの構築
:id: UT_MODEL
:layout: focus
:targets: REQ_MODEL

モデル構築関数 `build_model` の単体テスト仕様である。
```

:::

::::

## 演算子と端子順

::::{dropdown} 1. 演算子と端子順

:::{dropdown} 1.1. 観点定義

観点 ID: `TV_BLOCK` ／ 分類: 同値分割

```{test_view} 演算子と端子順
:id: TV_BLOCK
:layout: focus
:in_spec: UT_MODEL
:viewpoint: domain
:technique: equivalence_partition

演算子ごとに、ブロックの種類、定数、端子順、配置を確認する。
```

:::

:::{dropdown} 1.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
```

:::

:::{dropdown} 1.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
