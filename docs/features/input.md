# E1　式の入力と出力先の選択（外部テスト仕様）

::::{dropdown} 概要

対象要求: {need}`REQ_INPUT <REQ_INPUT>`。電卓画面で式と出力先を指定する操作の外部テスト仕様である。

:::{dropdown} TS_INPUT

```{external_spec} 式の入力と出力先の選択
:id: TS_INPUT
:layout: focus
:targets: REQ_INPUT

電卓画面で式と出力先を指定する操作の外部テスト仕様である。
```

:::

::::

## 数字入力

::::{dropdown} 1. 数字入力

:::{dropdown} 1.1. 観点定義

観点 ID: `TV_DIGIT` ／ 分類: 状態遷移

```{test_view} 数字入力
:id: TV_DIGIT
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

数字キーを単発または連続で押し、入力順と先頭ゼロを含む式表示を確認する。
```

:::

:::{dropdown} 1.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DIGIT)
:sort: case_no
```

:::

:::{dropdown} 1.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DIGIT)
:sort: case_no
```

:::

::::

## 演算キー

::::{dropdown} 2. 演算キー

:::{dropdown} 2.1. 観点定義

観点 ID: `TV_OPERATOR` ／ 分類: 状態遷移

```{test_view} 演算キー
:id: TV_OPERATOR
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

数字入力後に四則演算キーを押し、入力した演算子に対応する式表示を確認する。
```

:::

:::{dropdown} 2.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_OPERATOR)
:sort: case_no
```

:::

:::{dropdown} 2.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_OPERATOR)
:sort: case_no
```

:::

::::

## 1字削除

::::{dropdown} 3. 1字削除

:::{dropdown} 3.1. 観点定義

観点 ID: `TV_DELETE` ／ 分類: 状態遷移

```{test_view} 1字削除
:id: TV_DELETE
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

空・1文字・複数文字の表示で削除キーを押し、操作回数に応じた式表示を確認する。
```

:::

:::{dropdown} 3.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DELETE)
:sort: case_no
```

:::

:::{dropdown} 3.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DELETE)
:sort: case_no
```

:::

::::

## 全消去

::::{dropdown} 4. 全消去

:::{dropdown} 4.1. 観点定義

観点 ID: `TV_CLEAR` ／ 分類: 状態遷移

```{test_view} 全消去
:id: TV_CLEAR
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

空・1文字・複数文字の表示でクリアキーを押し、操作後の式表示を確認する。
```

:::

:::{dropdown} 4.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_CLEAR)
:sort: case_no
```

:::

:::{dropdown} 4.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_CLEAR)
:sort: case_no
```

:::

::::

## ファイル選択の確定と中止

::::{dropdown} 5. ファイル選択

:::{dropdown} 5.1. 観点定義

観点 ID: `TV_PICK` ／ 分類: 状態遷移

```{test_view} ファイル選択の確定と中止
:id: TV_PICK
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

保存先の参照で別名を確定した場合とキャンセルした場合について、出力先欄の値を確認する。
```

:::

:::{dropdown} 5.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
```

:::

:::{dropdown} 5.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
```

:::

::::

## 入力不備の通知

::::{dropdown} 6. 入力不備の通知

:::{dropdown} 6.1. 観点定義

観点 ID: `TV_REJECT` ／ 分類: 異常応答・エラー推測

```{test_view} 入力不備の通知
:id: TV_REJECT
:layout: focus
:in_spec: TS_INPUT
:viewpoint: fault_response
:technique: error_guessing

不正な式で生成を指示したとき、拒否理由に応じた通知と入力式の保持を確認する。
```

:::

:::{dropdown} 6.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
```

:::

:::{dropdown} 6.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
