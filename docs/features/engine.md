# U3　生成処理の異常応答（単体テスト仕様）

```{unit_spec} 生成処理の異常応答
:id: UT_RUN
:layout: focus
:targets: REQ_RUN

生成処理 `generate` の異常時の単体テスト仕様である。
```

## 失敗した段階と元ファイルの保護

```{test_view} 失敗した段階と元ファイルの保護
:id: TV_FAULT
:layout: focus
:in_spec: UT_RUN
:viewpoint: fault_response
:technique: error_guessing

既存モデルがある状態で障害を1種類ずつ与え、例外コード、既存モデルの保持、ログの最終イベントを確認する。
```

**観点表**　{{ TV_FAULT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_FAULT)
:sort: case_no
```

項目 No. から詳細を開ける。実行環境と判定は {doc}`../results` に記載する。
