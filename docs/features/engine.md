# U3　生成処理の異常応答（単体テスト仕様）

```{unit_spec} 生成処理の異常応答
:id: UT_RUN
:layout: focus
:targets: REQ_RUN

生成処理 `generate` の異常時の単体テスト仕様である。
```

## スタブの終了と応答

```{test_view} スタブの終了と応答
:id: TV_RESPONSE
:layout: focus
:in_spec: UT_RUN
:viewpoint: fault_response
:technique: error_guessing

スタブの異常終了または不正な応答を与え、例外コード・既存モデル・ログの最終イベントを確認する。
```

**観点表**　{{ TV_RESPONSE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_RESPONSE)
:sort: case_no
```

## モデル保存とログ出力

```{test_view} モデル保存とログ出力
:id: TV_STORAGE
:layout: focus
:in_spec: UT_RUN
:viewpoint: fault_response
:technique: error_guessing

モデル置換またはログ出力に関わる障害を与え、例外コード・既存モデル・ログの最終イベントを確認する。
```

**観点表**　{{ TV_STORAGE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_STORAGE)
:sort: case_no
```

項目 No. から詳細を開ける。実行環境と判定は {doc}`../results` に記載する。
