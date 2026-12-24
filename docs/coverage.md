# トレーサビリティと網羅性

## 外部テスト項目がない仕様

**最初に、外部テストで検証されない仕様を探します。** 同じ要求の別の仕様に項目があっても、未網羅の仕様はこの表に残ります。
該当なしなら全仕様に直接リンクがあります。テストの合否は {doc}`results` で確認します。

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
例えば `TC_RECOVER` の検証対象に要求だけを残すと、要求の網羅を保ったまま再実行の仕様が未網羅になります。

## 外部テスト項目がない要求

```{needtable}
:filter-func: audit_cases.find(req_gap)
:columns: id;title as "未網羅の要求";targets_back as "テスト仕様"
:filter_warning: 外部テスト項目がない要求はありません。
```

テスト仕様の `targets` は担当範囲を表します。要求の直接検証には、外部テスト項目の `verifies` に要求 ID を指定します。
仕様から親の要求へたどれるだけでは、要求を検証したことにはなりません。

## 設計ごとのテスト要否と根拠

```{needtable}
:filter: type == "design"
:columns: id;design_test as "要否";test_reason as "判断の根拠";verifies_back as "直接リンクした項目"
```

`required` の設計に単体または外部の項目が直接リンクしているか確認します。
`optional` は対象外です。設計から実装への追跡はどちらにも必要です。

## テストが必要な設計に項目がない

```{needtable}
:filter-func: audit_cases.find(design_gap)
:columns: id;title as "設計";test_reason as "必要な理由"
:filter_warning: テストが必要な設計にはすべて項目があります。
```

## 本流の追跡

要求から実装へは各行の「下流」、実装から要求へは「上流」の ID をたどります。
テスト仕様は要求から、テスト結果はテスト項目からも参照できます。
このページは全項目を集計します。非 Windows 環境での `TC_BATCH` の未実施も、未合格と未完の一覧に反映します。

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

| 要求 | 種別 | 必須観点 | 網羅項目 |
| --- | --- | --- | --- |
| `REQ_CSV_IMP` | 単体テスト仕様 | `domain`（CSV 入力区分） | `valid`, `missing_unit` |
| `REQ_CSV_IMP` | 単体テスト仕様 | `interaction`（ini とパス） | `relative`, `invalid_limit` |
| `REQ_CSV_IMP` | 単体テスト仕様 | `boundary`（スタブの1件配列） | `single` |
| `REQ_CSV_IMP` | 外部テスト仕様 | `boundary`（境界値） | `before`, `at`, `after` |
| `REQ_CSV_IMP` | 外部テスト仕様 | `fault_response`（異常応答） | `missing_col` |
| `REQ_CSV_IMP` | 外部テスト仕様 | `state`（状態遷移） | `recover` |
| `REQ_CSV_IMP` | 外部テスト仕様 | `interaction`（Windows バッチ起動） | `windows_launch` |

適用表の正本は `audit_cases.py` の `PLAN` です。各テスト仕様に観点と項目を登録し、各項目を同じ仕様の観点に一つずつ割り当てます。

```{needtable}
:filter: type in ("unit_spec", "external_spec")
:columns: id;type_name as "種別";targets as "要求";in_spec_back as "テスト観点";checks_back as "テスト項目"
```

## テスト観点と対応する項目

```{needtable}
:filter: type == "test_view"
:columns: id;in_spec as "テスト仕様";viewpoint as "観点";technique as "技法";covers_back as "テスト項目"
```

## テスト項目から観点・検証対象・結果へ

```{needtable}
:filter: type == "test"
:columns: id;checks as "テスト仕様";covers as "観点";item as "網羅項目";verifies as "検証対象";records_back as "テスト結果"
```

## 本流の接続先や実装の割り当てに不備がある要求・仕様・設計

```{needtable}
:filter-func: audit_cases.find(chain)
:columns: id;type_name;title
```

## 親リンクや結果の種別が不正

```{needtable}
:filter-func: audit_cases.find(links)
:columns: id;type_name;title
```

## テスト仕様が一つもない要求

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
:columns: id;checks;covers;item
```

## 検証対象が要求の本流にないテスト項目

```{needtable}
:filter-func: audit_cases.find(target)
:columns: id;checks;verifies
```

## 網羅項目に不足・余分・重複がある観点

```{needtable}
:filter-func: audit_cases.find(items)
:columns: id;in_spec;viewpoint;covers_back
```

## テスト項目なし・結果なし・未合格のテスト仕様

```{needtable}
:filter-func: audit_cases.find(pending)
:columns: id;type_name;title;checks_back
```

## 対象の結果がない・重複・スキップのテスト項目

```{needtable}
:filter-func: audit_cases.find(unknown)
:columns: id;checks;item;records_back
```

## 失敗または実行エラーのテスト項目

```{needtable}
:filter-func: audit_cases.find(failed)
:columns: id;checks;item;records_back
```

## 本流・テスト仕様・テスト結果が未完の要求

```{needtable}
:filter-func: audit_cases.find(open)
:columns: id;title
```
