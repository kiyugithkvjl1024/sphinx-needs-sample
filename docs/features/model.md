# E2　四則演算モデルの生成（外部テスト仕様）

```{external_spec} 四則演算モデルの生成
:id: TS_MODEL
:layout: focus
:targets: REQ_MODEL

電卓画面から四則演算モデルを生成する外部テスト仕様である。
```

## 演算の種類と除数の境界

```{test_view} 演算の種類と除数の境界
:id: TV_MODEL
:layout: focus
:in_spec: TS_MODEL
:viewpoint: interaction
:technique: decision_table

演算の種類と右辺を変え、保存した JSON の内容とプレビューの演算ブロックを照合する。
```

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
```

対応する要求・仕様・設計・実装の定義は別文書（{doc}`../spec`）、実行環境と判定は別文書（{doc}`../results`）を参照する。
