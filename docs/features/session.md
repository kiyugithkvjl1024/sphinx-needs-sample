# E4　起動設定と生成中の操作（外部テスト仕様）

::::{dropdown} 外部テスト仕様の概要・定義を開く（TS_SESSION｜対象要求: REQ_RUN）

INI を読み込んだ電卓画面で、生成中と処理完了後の動作を確認する。

:::{dropdown} 外部テスト仕様カード（TS_SESSION）

```{external_spec} 起動設定と生成中の操作
:id: TS_SESSION
:layout: focus
:targets: REQ_RUN

INI を読み込んだ電卓画面で、生成中と処理完了後の動作を確認する。
```

:::

::::

## 生成中の再操作と終了要求

::::{dropdown} 生成中の再操作と終了要求の内容を開く（TV_SESSION｜状態遷移）

:::{dropdown} テスト目的・内容と観点定義（TV_SESSION｜状態遷移）：起動設定の適用と生成中の重複・中断防止を確認

```{test_view} 生成中の再操作と終了要求
:id: TV_SESSION
:layout: focus
:in_spec: TS_SESSION
:viewpoint: state
:technique: state_transition

相対パスを指定した INI を読み込み、生成中に再生成または終了を試みる。全ボタンと出力先欄の状態、応答期限、通知、完了後の画面と保存先を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_SESSION,TV_SESSION)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_SESSION,TV_SESSION)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書への参照

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`） を参照する。

:::
