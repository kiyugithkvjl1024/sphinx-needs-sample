# E3　起動・終了とファイル出力（外部テスト仕様）

```{external_spec} 起動・終了とファイル出力
:id: TS_RUN
:layout: focus
:targets: REQ_RUN

電卓画面から生成を指示し、終了、保存、ログを確認する外部テスト仕様である。
```

## 初回生成と上書き

```{test_view} 初回生成と上書き
:id: TV_SAVE
:layout: focus
:in_spec: TS_RUN
:viewpoint: state
:technique: state_transition

生成中のボタンの状態と、重ねて生成を試みたときの起動数を確認する。生成終了後は、モデルとログが新規作成または更新されたことを確認する。
```

**観点表**　{{ TV_SAVE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
```

## 異常応答とタイムアウト

```{test_view} 異常応答とタイムアウト
:id: TV_STOP
:layout: focus
:in_spec: TS_RUN
:viewpoint: fault_response
:technique: error_guessing

モデルの欠落または応答停止が発生したとき、画面の通知、生成の終了、既存モデルの保持を確認する。
```

**観点表**　{{ TV_STOP }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
```

## 保存先の受付条件

```{test_view} 保存先の受付条件
:id: TV_PATH
:layout: focus
:in_spec: TS_RUN
:viewpoint: domain
:technique: equivalence_partition

出力先の指定を変えて生成を指示し、通知とファイルの有無を確認する。
```

**観点表**　{{ TV_PATH }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
```

項目 No. から詳細を開ける。実行環境と判定は {doc}`../results` に記載する。
