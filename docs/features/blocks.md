# U2　ブロックの構築（単体テスト仕様）

::::{dropdown} 単体テスト仕様の概要・定義を開く（UT_MODEL｜対象要求: REQ_MODEL）

モデル構築関数 `build_model` の単体テスト仕様である。

:::{dropdown} 単体テスト仕様カード（UT_MODEL）

```{unit_spec} ブロックの構築
:id: UT_MODEL
:layout: focus
:targets: REQ_MODEL

モデル構築関数 `build_model` の単体テスト仕様である。
```

:::

::::

## 演算子と端子順

::::{dropdown} 演算子と端子順の内容を開く（TV_BLOCK｜同値分割）

:::{dropdown} テスト目的・内容と観点定義（TV_BLOCK）：演算子に応じたブロック種別と左右の端子接続順を確認

```{test_view} 演算子と端子順
:id: TV_BLOCK
:layout: focus
:in_spec: UT_MODEL
:viewpoint: domain
:technique: equivalence_partition

演算子ごとに、ブロックの種類、定数、端子順、配置を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書への参照

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
