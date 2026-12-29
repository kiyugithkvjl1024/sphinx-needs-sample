# E3　起動・終了とファイル出力（外部テスト仕様）

::::{dropdown} 概要

対象要求: {need}`REQ_RUN <REQ_RUN>`。電卓画面から生成を指示し、終了、保存、ログを確認する外部テスト仕様である。

:::{dropdown} TS_RUN

```{external_spec} 起動・終了とファイル出力
:id: TS_RUN
:layout: focus
:targets: REQ_RUN

電卓画面から生成を指示し、終了、保存、ログを確認する外部テスト仕様である。
```

:::

::::

## 初回生成と上書き

::::{dropdown} 1. 初回生成と上書き

:::{dropdown} 1.1. 観点定義

観点 ID: `TV_SAVE` ／ 分類: 状態遷移

```{test_view} 初回生成と上書き
:id: TV_SAVE
:layout: focus
:in_spec: TS_RUN
:viewpoint: state
:technique: state_transition

生成中のボタン状態と重複起動防止を確認し、終了後にモデルとログが新規作成または更新されることを確認する。
```

:::

:::{dropdown} 1.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
```

:::

:::{dropdown} 1.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
```

:::

::::

## 異常応答とタイムアウト

::::{dropdown} 2. 異常応答とタイムアウト

:::{dropdown} 2.1. 観点定義

観点 ID: `TV_STOP` ／ 分類: 異常応答・エラー推測

```{test_view} 異常応答とタイムアウト
:id: TV_STOP
:layout: focus
:in_spec: TS_RUN
:viewpoint: fault_response
:technique: error_guessing

ブロックの欠落または応答停止が発生したとき、画面の通知、プロセス回収、既存モデルの保持を確認する。
```

:::

:::{dropdown} 2.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
```

:::

:::{dropdown} 2.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
```

:::

::::

## 保存先の受付条件

::::{dropdown} 3. 保存先の受付条件

:::{dropdown} 3.1. 観点定義

観点 ID: `TV_PATH` ／ 分類: 同値分割

```{test_view} 保存先の受付条件
:id: TV_PATH
:layout: focus
:in_spec: TS_RUN
:viewpoint: domain
:technique: equivalence_partition

出力先の指定を変えて生成を指示し、画面の応答、ファイルの有無、ログを確認する。
```

:::

:::{dropdown} 3.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
```

:::

:::{dropdown} 3.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
```

:::

::::

## 保存の失敗とパスの競合

::::{dropdown} 4. 保存失敗とパス競合

:::{dropdown} 4.1. 観点定義

観点 ID: `TV_WRITE` ／ 分類: 異常応答・エラー推測

```{test_view} 保存の失敗とパスの競合
:id: TV_WRITE
:layout: focus
:in_spec: TS_RUN
:viewpoint: fault_response
:technique: error_guessing

既存モデルを配置し、置換時の権限エラーとモデル・ログのパス競合で、画面通知、起動と回収、保存内容、ログを照合する。
```

:::

:::{dropdown} 4.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_WRITE)
:sort: case_no
```

:::

:::{dropdown} 4.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_WRITE)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
