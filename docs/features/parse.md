# U1　式の解析（単体テスト仕様）

::::{dropdown} 単体テスト仕様の概要・定義を開く（UT_PARSE｜対象要求: REQ_INPUT）

式の解析関数 `parse_expression` の単体テスト仕様である。

:::{dropdown} 単体テスト仕様カード（UT_PARSE）

```{unit_spec} 式の解析
:id: UT_PARSE
:layout: focus
:targets: REQ_INPUT

式の解析関数 `parse_expression` の単体テスト仕様である。
```

:::

::::

## 整数の範囲と桁数

::::{dropdown} 整数の範囲と桁数の内容を開く（TV_LIMIT｜境界値・境界値分析）

:::{dropdown} テスト目的・内容と観点定義（TV_LIMIT）：両辺の許容範囲と、桁の上限を超えた入力の拒否を確認

```{test_view} 整数の範囲と桁数
:id: TV_LIMIT
:layout: focus
:in_spec: UT_PARSE
:viewpoint: boundary
:technique: boundary_value

左右の数値を境界値または5桁とし、解析結果または桁数超過の例外を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_LIMIT)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_LIMIT)
:sort: case_no
```

:::

::::

## 先頭ゼロと数値変換

::::{dropdown} 先頭ゼロと数値変換の内容を開く（TV_ZERO｜境界値・境界値分析）

:::{dropdown} テスト目的・内容と観点定義（TV_ZERO）：先頭ゼロ付き整数の変換と、変換後のゼロ除算判定を確認

```{test_view} 先頭ゼロと数値変換
:id: TV_ZERO
:layout: focus
:in_spec: UT_PARSE
:viewpoint: boundary
:technique: boundary_value

先頭ゼロ付きの数値を含む除算を解析し、数値変換結果またはゼロ除算の例外を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_ZERO)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_ZERO)
:sort: case_no
```

:::

::::

## 構文違反

::::{dropdown} 構文違反の内容を開く（TV_SYNTAX｜同値分割）

:::{dropdown} テスト目的・内容と観点定義（TV_SYNTAX）：式の書式に従わない入力の拒否を確認

```{test_view} 構文違反
:id: TV_SYNTAX
:layout: focus
:in_spec: UT_PARSE
:viewpoint: domain
:technique: equivalence_partition

小数または複数の演算子を含む式を解析し、構文違反の例外を確認する。
```

:::

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_SYNTAX)
:sort: case_no
```

:::

:::{dropdown} 項目表（共通の条件・共通の期待値・テスト項目）

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_SYNTAX)
:sort: case_no
```

:::

::::

:::{dropdown} 関連文書への参照

対応する要求は {doc}`../requirements`、仕様は {doc}`../spec`、設計は {doc}`../design`、実装対応表は {doc}`../implementation`、実行結果とテスト対象の版はテスト報告書（{doc}`../report`）を参照する。

:::
