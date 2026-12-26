# E2　四則演算モデルの生成（外部テスト仕様）

```{external_spec} 四則演算モデルの生成
:id: TS_MODEL
:layout: focus
:targets: REQ_MODEL

電卓画面を対象に、次の観点ごとにテスト項目を定めます。
```

## 演算の種類と除数の境界

```{test_view} 演算の種類と除数の境界
:id: TV_MODEL
:layout: focus
:in_spec: TS_MODEL
:viewpoint: interaction
:technique: decision_table

電卓で左辺8、指定した演算と右辺を入力して生成します。保存した JSON の内容と画面の演算ブロックを照合します。
```

**観点表**　{{ TV_MODEL }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
:columns: case_no as "No.";operator_name as "演算";right_value as "右辺"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
:columns: case_no as "No.";operator_name as "演算";right_value as "右辺";input_note as "補足";exp_block as "演算ブロック";exp_values as "定数 A・B";exp_wires as "接続";exp_layout as "座標";exp_preview as "画面の OP"
```

項目 No. から詳細へ進めます。実行した環境と判定は {doc}`../results` に記載します。
