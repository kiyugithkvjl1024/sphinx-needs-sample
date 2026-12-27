# U1　式の解析（単体テスト仕様）

```{unit_spec} 式の解析
:id: UT_PARSE
:layout: focus
:targets: REQ_INPUT

式の解析関数 `parse_expression` の単体テスト仕様である。
```

## 入力の境界と書式

```{test_view} 入力の境界と書式
:id: TV_PARSE
:layout: focus
:in_spec: UT_PARSE
:viewpoint: boundary
:technique: boundary_value

左右の数値、桁数、先頭ゼロ、書式を変え、解析結果 `(左辺, 演算子, 右辺)` または例外コードを確認する。
```

**観点表**　{{ TV_PARSE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_PARSE)
:sort: case_no
```

項目 No. から詳細を開ける。実行環境と判定は {doc}`../results` に記載する。
