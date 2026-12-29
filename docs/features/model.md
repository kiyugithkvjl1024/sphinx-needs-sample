# E2　四則演算モデルの生成（外部テスト仕様）

::::{dropdown} 概要

:::{dropdown} TS_MODEL

```{external_spec} 四則演算モデルの生成
:id: TS_MODEL
:layout: focus
:targets: REQ_MODEL

電卓画面から四則演算モデルを生成する外部テスト仕様である。
```

:::

::::

## 演算の種類と除数の境界

::::{dropdown} 1. 演算と除数の境界

:::{dropdown} 1.1. 観点定義

分類: 組合せ・デシジョンテーブル

```{test_view} 演算の種類と除数の境界
:id: TV_MODEL
:layout: focus
:in_spec: TS_MODEL
:viewpoint: interaction
:technique: decision_table

演算の種類と右辺を変え、保存した JSON の内容とプレビューの演算ブロックを照合する。
```

:::

:::{dropdown} 1.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
```

:::

:::{dropdown} 1.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書

{doc}`要求仕様書 <../requirements>`

:::
