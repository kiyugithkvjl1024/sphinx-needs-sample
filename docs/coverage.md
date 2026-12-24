# トレーサビリティと網羅性

## 外部テスト項目がない仕様

**最初に、外部テストで検証されていない仕様を探します。** 同じ要求の別の仕様に項目があっても、未網羅の仕様はこの表に残ります。
該当がなければ全仕様に直接リンクがあります。テストの合否は {doc}`results` で確認します。

```{needtable}
:filter-func: audit_cases.find(spec_gap)
:columns: id;title as "未網羅の仕様";specifies as "要求"
:filter_warning: 外部テスト項目がない仕様はありません。
```

## 仕様ごとの検証項目

```{needtable}
:filter: type == "spec"
:columns: id;title as "仕様";specifies as "要求";verifies_back as "直接リンクした項目（全種別）"
```

逆リンクには単体テストも表示されます。上の未網羅判定には、同じ要求の外部テスト仕様とその観点に属する項目の `verifies` だけを使います。
たとえば `TC_RECOVER` の検証対象に要求だけを残すと、要求の網羅を保ったまま再実行の仕様が未網羅になります。

## 外部テスト項目がない要求

```{needtable}
:filter-func: audit_cases.find(req_gap)
:columns: id;title as "未網羅の要求";targets_back as "テスト仕様"
:filter_warning: 外部テスト項目がない要求はありません。
```

テスト仕様の `targets` は担当範囲を表します。要求の直接検証には、外部テスト項目の `verifies` に要求 ID を指定します。
仕様から親の要求にたどれるだけでは、要求を検証したことにはなりません。

## 設計ごとのテスト要否と根拠

```{needtable}
:filter: type == "design"
:columns: id;design_test as "要否";test_reason as "判断の根拠";verifies_back as "直接リンクした項目"
```

`required` の設計に単体または外部テスト項目が直接リンクしているか確認します。
`optional` は対象外です。設計から実装への追跡は要否にかかわらず必要です。

## テストが必要だが項目がない設計

```{needtable}
:filter-func: audit_cases.find(design_gap)
:columns: id;title as "設計";test_reason as "必要な理由"
:filter_warning: テストが必要な設計にはすべて項目があります。
```

## 本流の追跡

要求から実装へは各行の「下流」、実装から要求へは「上流」の ID をたどります。
テスト仕様は要求から、テスト結果はテスト項目からも参照できます。
このページでは全項目を集計するため、非 Windows 環境での `TC_BATCH` の未実施も、未合格や未完の一覧に反映されます。

```{needtable}
:filter: type in ("req", "spec", "design", "impl")
:columns: id;type_name as "工程";title as "内容";links as "上流";links_back as "下流"
```

## 実装ごとの直接検証

```{needtable}
:filter: type == "impl"
:columns: id;title as "構成要素";implements as "設計";verifies_back as "テスト項目"
```

## テスト仕様に含まれる観点と項目

各機能のページで、節ごとに観点表とその直下の項目表を確認できます。
`matrix.py` の `AXES` が観点の選択肢、`PLAN` が機能別の必須の観点グループと組み合わせを定めます。

```{needtable}
:filter: type in ("unit_spec", "external_spec")
:columns: id;type_name as "種別";targets as "要求";in_spec_back as "テスト観点";checks_back as "テスト項目"
```

## 観点グループと対応する項目

```{needtable}
:filter: type == "test_view"
:columns: id;in_spec as "テスト仕様";viewpoint as "分類";technique as "技法";covers_back as "テスト項目"
```

## テスト項目から観点・検証対象・結果へ

```{needtable}
:filter: type == "test"
:columns: id;checks as "テスト仕様";covers as "観点";case_no as "No.";verifies as "検証対象";records_back as "テスト結果"
```

## 本流の接続先や実装の割り当てに不備がある要求・仕様・設計

```{needtable}
:filter-func: audit_cases.find(chain)
:columns: id;type_name;title
```

## 親リンクや結果の種別に不備がある要素

```{needtable}
:filter-func: audit_cases.find(links)
:columns: id;type_name;title
```

## テスト仕様が1つもない要求

```{needtable}
:filter-func: audit_cases.find(untested)
:columns: id;title
```

## 適用表にない要求、単体・外部のテスト仕様が不足・重複する要求

```{needtable}
:filter-func: audit_cases.find(levels)
:columns: id;title;targets_back
```

## 必須観点に不足・余分・重複があるテスト仕様

```{needtable}
:filter-func: audit_cases.find(views)
:columns: id;title;in_spec_back
```

## テスト項目がない観点

```{needtable}
:filter-func: audit_cases.find(empty)
:columns: id;in_spec;viewpoint
```

## 観点に未所属または所属が不正なテスト項目

```{needtable}
:filter-func: audit_cases.find(orphan)
:columns: id;checks;covers;case_no
```

## 検証対象が要求の本流にないテスト項目

```{needtable}
:filter-func: audit_cases.find(target)
:columns: id;checks;verifies
```

## 組み合わせに不足・余分・重複がある観点

該当する節の ID から観点表を開けます。CLI では選択値を列順で表示します。
たとえば E1-02 を取り除くと、入力行数と既存出力の組み合わせ `(1000, なし)` が不足します。

```{needtable}
:filter-func: audit_cases.find(items)
:columns: id;in_spec;title;covers_back
:filter_warning: 組み合わせの過不足・重複はありません。
```

## 観点値に未設定・範囲外・他の節の値がある項目

```{needtable}
:filter-func: audit_cases.find(values)
:columns: id;case_no;covers
```

## 観点値と入力条件が一致しない項目

項目詳細の入力条件は、項目表に並ぶ観点の選択値と補足から生成します。
手書きによる選択値の転記が残っていないかを確認します。期待値の妥当性はレビューの対象です。

```{needtable}
:filter-func: audit_cases.find(condition)
:columns: id;case_no as "No.";covers as "観点グループ";stimulus as "入力・テスト条件"
:filter_warning: 観点値と入力条件の不一致はありません。
```

## 観測点別の期待値に不備がある項目

テスト仕様で定めた期待値欄の不足、別の仕様の欄の混入、実行回数と値の数の不一致を検出します。
CLI では項目 No. とフィールド名を確認できます。

```{needtable}
:filter-func: audit_cases.find(expectations)
:columns: id;case_no as "No.";checks;covers
:filter_warning: 期待値の欄と実行回数に過不足はありません。
```

## 項目 No. の重複・書式不備

```{needtable}
:filter-func: audit_cases.find(number)
:columns: id;case_no;checks
```

## テスト項目なし・結果なし・未合格のテスト仕様

```{needtable}
:filter-func: audit_cases.find(pending)
:columns: id;type_name;title;checks_back
```

## 対象の結果がない、または重複・スキップされたテスト項目

```{needtable}
:filter-func: audit_cases.find(unknown)
:columns: id;checks;case_no;records_back
```

## 失敗または実行エラーのテスト項目

```{needtable}
:filter-func: audit_cases.find(failed)
:columns: id;checks;case_no;records_back
```

## 本流・テスト仕様・テスト結果が未完の要求

```{needtable}
:filter-func: audit_cases.find(open)
:columns: id;title
```
