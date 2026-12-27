# U1　式の解析（単体テスト仕様）

```{unit_spec} 式の解析
:id: UT_PARSE
:layout: focus
:targets: REQ_INPUT

式の解析関数 `parse_expression` の単体テスト仕様である。
```

## 整数の範囲と桁数

```{test_view} 整数の範囲と桁数
:id: TV_LIMIT
:layout: focus
:in_spec: UT_PARSE
:viewpoint: boundary
:technique: boundary_value

左右の数値を境界値または5桁とし、解析結果または桁数超過の例外を確認する。
```

**観点表**　{{ TV_LIMIT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_LIMIT)
:sort: case_no
```

## 先頭ゼロと数値変換

```{test_view} 先頭ゼロと数値変換
:id: TV_ZERO
:layout: focus
:in_spec: UT_PARSE
:viewpoint: boundary
:technique: boundary_value

先頭ゼロ付きの数値を含む除算を解析し、数値変換結果またはゼロ除算の例外を確認する。
```

**観点表**　{{ TV_ZERO }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_ZERO)
:sort: case_no
```

## 構文違反

```{test_view} 構文違反
:id: TV_SYNTAX
:layout: focus
:in_spec: UT_PARSE
:viewpoint: domain
:technique: equivalence_partition

小数または複数の演算子を含む式を解析し、構文違反の例外を確認する。
```

**観点表**　{{ TV_SYNTAX }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_SYNTAX)
:sort: case_no
```

項目 No. から詳細を開ける。実行環境と判定は {doc}`../results` に記載する。
