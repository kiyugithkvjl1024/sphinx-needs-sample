# U1　INI 設定の解決（単体テスト仕様）

```{unit_spec} INI 設定の解決
:id: UT_CONFIG
:layout: focus
:targets: REQ_CSV_IMP

起動元とは別のディレクトリに配置した INI を読み込み、パスの基準と上限の型を確認します。
```

## 相対パスと上限の解釈

```{test_view} 相対パスと上限の解釈
:id: TV_CONFIG
:layout: focus
:in_spec: UT_CONFIG
:viewpoint: interaction
:technique: equivalence_partition

パス指定を相対パスに固定し、上限が整数に変換できる場合とできない場合を比較します。
```

**観点表**　{{ TV_CONFIG }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_CONFIG,TV_CONFIG)
:sort: case_no
:columns: case_no as "No.";path_mode as "パス指定";limit_value as "上限設定"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(UT_CONFIG,TV_CONFIG)
:sort: case_no
:colwidths: 8,9,9,18,10,10,10,12,14
:columns: case_no as "No.";path_mode as "パス指定";limit_value as "上限設定";input_note as "補足";exp_input as "入力パス";exp_output as "出力パス";exp_limit as "上限（整数）";exp_backend as "バックエンド";exp_error as "例外"
```

項目表の No. から手順と合否基準を開けます。判定は {doc}`../results` で確認できます。
