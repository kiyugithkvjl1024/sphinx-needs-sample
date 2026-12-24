# U1　INI 設定の解決（単体テスト仕様）

```{unit_spec} INI 設定の解決
:id: UT_CONFIG
:targets: REQ_CSV_IMP

起動元とは別のディレクトリに置いた INI を読み、パスの基準と上限の型を確認します。
```

## 相対パスと上限の解釈

```{test_view} 相対パスと上限の解釈
:id: TV_CONFIG
:in_spec: UT_CONFIG
:viewpoint: interaction
:technique: equivalence_partition

相対パスに固定し、上限が整数に変換できる場合とできない場合を比べます。
```

**観点表**　{{ TV_CONFIG }}

```{needtable}
:filter-func: matrix.select(UT_CONFIG,TV_CONFIG)
:sort: case_no
:columns: case_no as "No.";path_mode as "パス指定";limit_value as "上限設定"
```

## 項目表

各 No. の詳細手順と合否基準は {doc}`../items`、実行時の判定は {doc}`../results` に記録します。

```{needtable}
:filter-func: matrix.select(UT_CONFIG)
:sort: case_no
:columns: case_no as "No.";stimulus as "入力・テスト条件";expected as "期待値"
```
