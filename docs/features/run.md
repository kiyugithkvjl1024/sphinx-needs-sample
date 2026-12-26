# E3　起動・終了とファイル出力（外部テスト仕様）

```{external_spec} 起動・終了とファイル出力
:id: TS_RUN
:layout: focus
:targets: REQ_RUN

電卓画面を対象に、次の観点ごとにテスト項目を定めます。
```

## 初回生成と上書き

```{test_view} 初回生成と上書き
:id: TV_SAVE
:layout: focus
:in_spec: TS_RUN
:viewpoint: state
:technique: state_transition

生成中にもう一度生成を試みます。ボタンの状態、子プロセスの PID と終了、出力の全内容、ログの順番を確認します。
```

**観点表**　{{ TV_SAVE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
:columns: case_no as "No.";prior as "既存モデル";history as "既存ログ"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
:columns: case_no as "No.";prior as "既存モデル";history as "既存ログ";input_note as "補足";exp_message as "画面の応答";exp_starts as "起動数";exp_closed as "終了確認";exp_file as "モデル";exp_events as "ログ順序"
```

## 異常応答とタイムアウト

```{test_view} 異常応答とタイムアウト
:id: TV_STOP
:layout: focus
:in_spec: TS_RUN
:viewpoint: fault_response
:technique: error_guessing

異常な応答または応答停止を模した子プロセスを使い、画面の通知、終了、保存先、ログを照合します。
```

**観点表**　{{ TV_STOP }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
:columns: case_no as "No.";response_kind as "スタブ応答";prior as "既存モデル"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
:columns: case_no as "No.";response_kind as "スタブ応答";prior as "既存モデル";input_note as "補足";exp_message as "画面の応答";exp_starts as "起動数";exp_closed as "終了確認";exp_file as "モデル";exp_events as "ログ順序"
```

## 保存先の受付条件

```{test_view} 保存先の受付条件
:id: TV_PATH
:layout: focus
:in_spec: TS_RUN
:viewpoint: domain
:technique: equivalence_partition

出力先欄に指定のパスを入力し、生成を押して応答とファイルの有無を調べます。
```

**観点表**　{{ TV_PATH }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
:columns: case_no as "No.";path_kind as "出力先"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
:columns: case_no as "No.";path_kind as "出力先";input_note as "補足";exp_message as "画面の応答";exp_starts as "起動数";exp_closed as "終了確認";exp_file as "モデル";exp_events as "ログ順序"
```

項目 No. から詳細へ進めます。実行した環境と判定は {doc}`../results` に記載します。
