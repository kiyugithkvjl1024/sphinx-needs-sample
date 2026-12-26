# U1　式の解析（単体テスト仕様）

```{unit_spec} 式の解析
:id: UT_PARSE
:layout: focus
:targets: REQ_INPUT

parse_expression を対象に、次の観点ごとにテスト項目を定めます。
```

## 入力の境界と書式

```{test_view} 入力の境界と書式
:id: TV_PARSE
:layout: focus
:in_spec: UT_PARSE
:viewpoint: boundary
:technique: boundary_value

式を parse_expression に渡し、戻り値の3要素か例外コードを記録します。
```

**観点表**　{{ TV_PARSE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_PARSE)
:sort: case_no
:columns: case_no as "No.";formula as "入力式"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_PARSE)
:sort: case_no
:columns: case_no as "No.";formula as "入力式";input_note as "補足";exp_left as "左辺";exp_symbol as "演算子";exp_right as "右辺";exp_error as "例外"
```

項目 No. から詳細へ進めます。実行した環境と判定は {doc}`../results` に記載します。
