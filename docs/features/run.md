# E3　起動・終了とファイル出力（外部テスト仕様）

::::{dropdown} 外部テスト仕様の概要・定義を開く（TS_RUN｜対象要求: REQ_RUN）

電卓画面から生成を指示し、終了、保存、ログを確認する外部テスト仕様である。

:::{dropdown} 外部テスト仕様カード（TS_RUN）

```{external_spec} 起動・終了とファイル出力
:id: TS_RUN
:layout: focus
:targets: REQ_RUN

電卓画面から生成を指示し、終了、保存、ログを確認する外部テスト仕様である。
```

:::

::::

## 初回生成と上書き

::::{dropdown} 初回生成と上書きの内容を開く（TV_SAVE｜状態遷移）

:::{dropdown} テスト目的・内容と観点定義（TV_SAVE）：重複起動防止、プロセス終了確認、モデルの保存・置換とログ更新を確認

```{test_view} 初回生成と上書き
:id: TV_SAVE
:layout: focus
:in_spec: TS_RUN
:viewpoint: state
:technique: state_transition

生成中のボタン状態と重複起動防止を確認し、終了後にモデルとログが新規作成または更新されることを確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
```

:::

::::

## 異常応答とタイムアウト

::::{dropdown} 異常応答とタイムアウトの内容を開く（TV_STOP｜異常応答・エラー推測）

:::{dropdown} テスト目的・内容と観点定義（TV_STOP）：スタブ異常応答・タイムアウト時の通知、プロセス回収、既存モデル保護を確認

```{test_view} 異常応答とタイムアウト
:id: TV_STOP
:layout: focus
:in_spec: TS_RUN
:viewpoint: fault_response
:technique: error_guessing

ブロックの欠落または応答停止が発生したとき、画面の通知、プロセス回収、既存モデルの保持を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
```

:::

::::

## 保存先の受付条件

::::{dropdown} 保存先の受付条件の内容を開く（TV_PATH｜同値分割）

:::{dropdown} テスト目的・内容と観点定義（TV_PATH）：出力先パスの形式・拡張子・親フォルダ有無に応じた受付と拒否を確認

```{test_view} 保存先の受付条件
:id: TV_PATH
:layout: focus
:in_spec: TS_RUN
:viewpoint: domain
:technique: equivalence_partition

出力先の指定を変えて生成を指示し、画面の応答、ファイルの有無、ログを確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
```

:::

::::

## 保存の失敗とパスの競合

::::{dropdown} 保存の失敗とパスの競合の内容を開く（TV_WRITE｜異常応答・エラー推測）

:::{dropdown} テスト目的・内容と観点定義（TV_WRITE）：書き込み失敗やパス競合で既存モデルを破損しないことを確認

```{test_view} 保存の失敗とパスの競合
:id: TV_WRITE
:layout: focus
:in_spec: TS_RUN
:viewpoint: fault_response
:technique: error_guessing

既存モデルを配置し、置換時の権限エラーとモデル・ログのパス競合で、画面通知、起動と回収、保存内容、ログを照合する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_WRITE)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_WRITE)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書への参照

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
