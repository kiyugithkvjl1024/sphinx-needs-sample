# E2　JSON 出力の更新と復帰（外部テスト仕様）

```{external_spec} JSON 出力の更新と復帰
:id: TS_OUTPUT
:targets: REQ_CSV_IMP

既存の5件を正常入力の3件で置き換えます。異常終了を挟んでも同じ出力先に再実行できるか確認します。
```

## 直前の処理と出力の更新

```{test_view} 直前の処理と出力の更新
:id: TV_STATE
:in_spec: TS_OUTPUT
:viewpoint: state
:technique: state_transition

出力先と件数を固定し、正常入力を直接処理する場合と、必須列エラーの後に処理する場合を比べます。
```

**観点表**　{{ TV_STATE }}

```{needtable}
:filter-func: matrix.select(TS_OUTPUT,TV_STATE)
:sort: case_no
:columns: case_no as "No.";previous_run as "直前の処理";prior_output as "既存出力";row_count as "入力行数"
```

## 項目表

各 No. の詳細手順と合否基準は {doc}`../items`、実行時の判定は {doc}`../results` に記録します。

```{needtable}
:filter-func: matrix.select(TS_OUTPUT)
:sort: case_no
:columns: case_no as "No.";stimulus as "入力・テスト条件";expected as "期待値"
```
