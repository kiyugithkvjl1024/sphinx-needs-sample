# E2　四則演算モデルの生成（外部テスト仕様）

::::{dropdown} 外部テスト仕様の概要・定義を開く（TS_MODEL｜対象要求: REQ_MODEL）

電卓画面から四則演算モデルを生成する外部テスト仕様である。

:::{dropdown} 外部テスト仕様カード（TS_MODEL）

```{external_spec} 四則演算モデルの生成
:id: TS_MODEL
:layout: focus
:targets: REQ_MODEL

電卓画面から四則演算モデルを生成する外部テスト仕様である。
```

:::

::::

## 演算の種類と除数の境界

::::{dropdown} 演算の種類と除数の境界の内容を開く（TV_MODEL｜組合せ・デシジョンテーブル）

:::{dropdown} テスト目的・内容と観点定義（TV_MODEL）：四則演算と除数境界に応じた保存 JSON とプレビューの一致を確認

```{test_view} 演算の種類と除数の境界
:id: TV_MODEL
:layout: focus
:in_spec: TS_MODEL
:viewpoint: interaction
:technique: decision_table

演算の種類と右辺を変え、保存した JSON の内容とプレビューの演算ブロックを照合する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書への参照

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
