# U3　生成処理の異常応答（単体テスト仕様）

```{unit_spec} 生成処理の異常応答
:id: UT_RUN
:layout: focus
:targets: REQ_RUN

generate を対象に、次の観点ごとにテスト項目を定めます。
```

## 失敗した段階と元ファイルの保護

```{test_view} 失敗した段階と元ファイルの保護
:id: TV_FAULT
:layout: focus
:in_spec: UT_RUN
:viewpoint: fault_response
:technique: error_guessing

既存モデルを置き、生成処理に1種類の障害を与えます。例外、元のバイト列、ログの最終イベントを確認します。
```

**観点表**　{{ TV_FAULT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_FAULT)
:sort: case_no
:columns: case_no as "No.";fault as "障害"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_RUN,TV_FAULT)
:sort: case_no
:columns: case_no as "No.";fault as "障害";input_note as "補足";exp_error as "例外";exp_file as "出力ファイル";exp_tail as "ログ末尾"
```

項目 No. から詳細へ進めます。実行した環境と判定は {doc}`../results` に記載します。
