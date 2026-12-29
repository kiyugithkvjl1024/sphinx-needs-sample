# E1　式の入力と出力先の選択（外部テスト仕様）

::::{dropdown} 外部テスト仕様の概要・定義を開く（TS_INPUT｜対象要求: REQ_INPUT）

電卓画面で式と出力先を指定する操作の外部テスト仕様である。

:::{dropdown} 外部テスト仕様カード（TS_INPUT）

```{external_spec} 式の入力と出力先の選択
:id: TS_INPUT
:layout: focus
:targets: REQ_INPUT

電卓画面で式と出力先を指定する操作の外部テスト仕様である。
```

:::

::::

## 数字入力

::::{dropdown} 数字入力の内容を開く（TV_DIGIT｜状態遷移）

:::{dropdown} テスト目的・内容と観点定義（TV_DIGIT）：数字キーの入力を順序どおり式表示に反映することを確認

```{test_view} 数字入力
:id: TV_DIGIT
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

数字キーを単発または連続で押し、入力順と先頭ゼロを含む式表示を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DIGIT)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DIGIT)
:sort: case_no
```

:::

::::

## 演算キー

::::{dropdown} 演算キーの内容を開く（TV_OPERATOR｜状態遷移）

:::{dropdown} テスト目的・内容と観点定義（TV_OPERATOR）：四則演算キーに対応する演算子を式表示に追加することを確認

```{test_view} 演算キー
:id: TV_OPERATOR
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

数字入力後に四則演算キーを押し、入力した演算子に対応する式表示を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_OPERATOR)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_OPERATOR)
:sort: case_no
```

:::

::::

## 1字削除

::::{dropdown} 1字削除の内容を開く（TV_DELETE｜状態遷移）

:::{dropdown} テスト目的・内容と観点定義（TV_DELETE）：削除キーで末尾から1文字ずつ削除することを確認

```{test_view} 1字削除
:id: TV_DELETE
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

空・1文字・複数文字の表示で削除キーを押し、操作回数に応じた式表示を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DELETE)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DELETE)
:sort: case_no
```

:::

::::

## 全消去

::::{dropdown} 全消去の内容を開く（TV_CLEAR｜状態遷移）

:::{dropdown} テスト目的・内容と観点定義（TV_CLEAR）：クリアキーで式表示をすべて消去することを確認

```{test_view} 全消去
:id: TV_CLEAR
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

空・1文字・複数文字の表示でクリアキーを押し、操作後の式表示を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_CLEAR)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_CLEAR)
:sort: case_no
```

:::

::::

## ファイル選択の確定と中止

::::{dropdown} ファイル選択の確定と中止の内容を開く（TV_PICK｜状態遷移）

:::{dropdown} テスト目的・内容と観点定義（TV_PICK）：参照の確定による出力先更新とキャンセルによる元パス維持を確認

```{test_view} ファイル選択の確定と中止
:id: TV_PICK
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

保存先の参照で別名を確定した場合とキャンセルした場合について、出力先欄の値を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
```

:::

::::

## 入力不備の通知

::::{dropdown} 入力不備の通知の内容を開く（TV_REJECT｜異常応答・エラー推測）

:::{dropdown} テスト目的・内容と観点定義（TV_REJECT）：不正な式での生成指示に対する理由別エラー通知と式保持を確認

```{test_view} 入力不備の通知
:id: TV_REJECT
:layout: focus
:in_spec: TS_INPUT
:viewpoint: fault_response
:technique: error_guessing

不正な式で生成を指示したとき、拒否理由に応じた通知と入力式の保持を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書への参照

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
