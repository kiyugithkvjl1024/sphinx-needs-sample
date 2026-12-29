# E4　起動設定と生成中の操作（外部テスト仕様）

::::{dropdown} 概要

:::{dropdown} TS_SESSION

```{external_spec} 起動設定と生成中の操作
:id: TS_SESSION
:layout: focus
:targets: REQ_RUN

INI を読み込んだ電卓画面で、生成中と処理完了後の動作を確認する。
```

:::

::::

## 生成中の再操作と終了要求

::::{dropdown} 1. 再操作と終了要求

:::{dropdown} 1.1. 観点定義

分類: 状態遷移

```{test_view} 生成中の再操作と終了要求
:id: TV_SESSION
:layout: focus
:in_spec: TS_SESSION
:viewpoint: state
:technique: state_transition

相対パスを指定した INI を読み込み、生成中に再生成または終了を試みる。全ボタンと出力先欄の状態、応答期限、通知、完了後の画面と保存先を確認する。
```

:::

:::{dropdown} 1.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_SESSION,TV_SESSION)
:sort: case_no
```

:::

:::{dropdown} 1.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_SESSION,TV_SESSION)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書

{doc}`要求仕様書 <../requirements>`

:::
