# U3　生成処理の異常応答（単体テスト仕様）

::::{dropdown} 概要

対象要求: {need}`REQ_RUN <REQ_RUN>`。生成処理 `generate` の異常時の単体テスト仕様である。

:::{dropdown} UT_RUN

```{unit_spec} 生成処理の異常応答
:id: UT_RUN
:layout: focus
:targets: REQ_RUN

生成処理 `generate` の異常時の単体テスト仕様である。
```

:::

::::

## スタブの終了と応答

::::{dropdown} 1. スタブの終了と応答

:::{dropdown} 1.1. 観点定義

観点 ID: `TV_RESPONSE` ／ 分類: 異常応答・エラー推測

```{test_view} スタブの終了と応答
:id: TV_RESPONSE
:layout: focus
:in_spec: UT_RUN
:viewpoint: fault_response
:technique: error_guessing

スタブの異常終了または不正な応答を与え、例外コード・既存モデル・ログの最終イベントを確認する。
```

:::

:::{dropdown} 1.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_RESPONSE)
:sort: case_no
```

:::

:::{dropdown} 1.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_RUN,TV_RESPONSE)
:sort: case_no
```

:::

::::

## モデル保存とログ出力

::::{dropdown} 2. モデル保存とログ出力

:::{dropdown} 2.1. 観点定義

観点 ID: `TV_STORAGE` ／ 分類: 異常応答・エラー推測

```{test_view} モデル保存とログ出力
:id: TV_STORAGE
:layout: focus
:in_spec: UT_RUN
:viewpoint: fault_response
:technique: error_guessing

モデル置換またはログ出力に関わる障害を与え、例外コード・既存モデル・ログの最終イベントを確認する。
```

:::

:::{dropdown} 2.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_STORAGE)
:sort: case_no
```

:::

:::{dropdown} 2.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_RUN,TV_STORAGE)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
