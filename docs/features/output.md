# E2　JSON 出力の更新と復帰（外部テスト仕様）

```{external_spec} JSON 出力の更新と復帰
:id: TS_OUTPUT
:layout: focus
:targets: REQ_CSV_IMP

既存出力の置換と、出力フォルダの作成・書き込みを確認します。異常終了を挟んでも、同じ出力先に対して再実行できるかを確認します。
```

## 直前の処理と出力の更新

```{test_view} 直前の処理と出力の更新
:id: TV_STATE
:layout: focus
:in_spec: TS_OUTPUT
:viewpoint: state
:technique: state_transition

出力先と件数を固定し、正常入力を直接処理する場合と、必須列エラーの後に処理する場合を比較します。
```

**観点表**　{{ TV_STATE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_OUTPUT,TV_STATE)
:sort: case_no
:columns: case_no as "No.";previous_run as "直前の処理";prior_output as "既存出力";row_count as "入力行数"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_OUTPUT,TV_STATE)
:sort: case_no
:colwidths: 8,10,9,9,15,9,13,14,13
:columns: case_no as "No.";previous_run as "直前の処理";prior_output as "既存出力";row_count as "入力行数";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

## 出力フォルダの作成と書き込み

```{test_view} 出力フォルダの作成と書き込み
:id: TV_DEST
:layout: focus
:in_spec: TS_OUTPUT
:viewpoint: fault_response
:technique: decision_table

正常な1行を使います。フォルダがなければ自動作成し、書き込みを拒否された場合は既存ファイルを保護します。親フォルダに作成権限がなければ、出力フォルダも JSON も作りません。
```

**観点表**　{{ TV_DEST }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_OUTPUT,TV_DEST)
:sort: case_no
:columns: case_no as "No.";output_dir as "出力フォルダ";prior_output as "既存出力"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_OUTPUT,TV_DEST)
:sort: case_no
:colwidths: 8,13,9,16,10,14,16,14
:columns: case_no as "No.";output_dir as "出力フォルダ";prior_output as "既存出力";input_note as "補足";exp_exit as "終了コード";exp_stdout as "標準出力";exp_stderr as "標準エラー";exp_json as "出力 JSON"
```

「空」は出力なしを表します。矢印の左が1回目、右が2回目の期待値です。

項目表の No. から手順と合否基準を開けます。判定は {doc}`../results` で確認できます。
