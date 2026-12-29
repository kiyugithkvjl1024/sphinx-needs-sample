# U1　式の解析（単体テスト仕様）

::::{dropdown} 概要

対象要求: {need}`REQ_INPUT <REQ_INPUT>`。式の解析関数 `parse_expression` の単体テスト仕様である。

:::{dropdown} UT_PARSE

```{unit_spec} 式の解析
:id: UT_PARSE
:layout: focus
:targets: REQ_INPUT

式の解析関数 `parse_expression` の単体テスト仕様である。
```

:::

::::

## 整数の範囲と桁数

::::{dropdown} 1. 整数の範囲と桁数

:::{dropdown} 1.1. 観点定義

観点 ID: `TV_LIMIT` ／ 分類: 境界値・境界値分析

```{test_view} 整数の範囲と桁数
:id: TV_LIMIT
:layout: focus
:in_spec: UT_PARSE
:viewpoint: boundary
:technique: boundary_value

左右の数値を境界値または5桁とし、解析結果または桁数超過の例外を確認する。
```

:::

:::{dropdown} 1.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_LIMIT)
:sort: case_no
```

:::

:::{dropdown} 1.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_LIMIT)
:sort: case_no
```

:::

::::

## 先頭ゼロと数値変換

::::{dropdown} 2. 先頭ゼロと数値変換

:::{dropdown} 2.1. 観点定義

観点 ID: `TV_ZERO` ／ 分類: 境界値・境界値分析

```{test_view} 先頭ゼロと数値変換
:id: TV_ZERO
:layout: focus
:in_spec: UT_PARSE
:viewpoint: boundary
:technique: boundary_value

先頭ゼロ付きの数値を含む除算を解析し、数値変換結果またはゼロ除算の例外を確認する。
```

:::

:::{dropdown} 2.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_ZERO)
:sort: case_no
```

:::

:::{dropdown} 2.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_ZERO)
:sort: case_no
```

:::

::::

## 構文違反

::::{dropdown} 3. 構文違反

:::{dropdown} 3.1. 観点定義

観点 ID: `TV_SYNTAX` ／ 分類: 同値分割

```{test_view} 構文違反
:id: TV_SYNTAX
:layout: focus
:in_spec: UT_PARSE
:viewpoint: domain
:technique: equivalence_partition

小数または複数の演算子を含む式を解析し、構文違反の例外を確認する。
```

:::

:::{dropdown} 3.2. 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_SYNTAX)
:sort: case_no
```

:::

:::{dropdown} 3.3. 項目表

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_SYNTAX)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
