# U3　生成処理の異常応答（単体テスト仕様）

::::{dropdown} 単体テスト仕様の概要・定義を開く（UT_RUN｜対象要求: REQ_RUN）

生成処理 `generate` の異常時の単体テスト仕様である。

:::{dropdown} 単体テスト仕様カード（UT_RUN）

```{unit_spec} 生成処理の異常応答
:id: UT_RUN
:layout: focus
:targets: REQ_RUN

生成処理 `generate` の異常時の単体テスト仕様である。
```

:::

::::

## スタブの終了と応答

::::{dropdown} スタブの終了と応答の内容を開く（TV_RESPONSE｜異常応答・エラー推測）

:::{dropdown} テスト目的・内容と観点定義（TV_RESPONSE）：異常終了や不正応答時の例外と既存モデル保持を確認

```{test_view} スタブの終了と応答
:id: TV_RESPONSE
:layout: focus
:in_spec: UT_RUN
:viewpoint: fault_response
:technique: error_guessing

スタブの異常終了または不正な応答を与え、例外コード・既存モデル・ログの最終イベントを確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_RESPONSE)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_RUN,TV_RESPONSE)
:sort: case_no
```

:::

::::

## モデル保存とログ出力

::::{dropdown} モデル保存とログ出力の内容を開く（TV_STORAGE｜異常応答・エラー推測）

:::{dropdown} テスト目的・内容と観点定義（TV_STORAGE）：保存やログ出力の障害時の例外と既存モデル保持を確認

```{test_view} モデル保存とログ出力
:id: TV_STORAGE
:layout: focus
:in_spec: UT_RUN
:viewpoint: fault_response
:technique: error_guessing

モデル置換またはログ出力に関わる障害を与え、例外コード・既存モデル・ログの最終イベントを確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_STORAGE)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_RUN,TV_STORAGE)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書への参照

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
