# トレーサビリティと網羅性

このページは、レビューで **「どこが未検証か」「どこが未実施・未合格か」「設計や計画に不備がないか」** を上から順に確認するための集計ページです。

まず **全体の結論** を確認し、続いて **パート1（未検証箇所）→ パート2（実行状況）→ パート3（内訳とトレーサビリティ一覧）→ パート4（整合性監査）** の順に内訳へ降りていけます。

(sec-summary)=
## 全体の網羅状況と結論

各確認軸の母数・判定条件と、詳細セクションへの導線です。不備や未検証がない項目は、対応する抽出表に問題がない旨のメッセージが表示されます。

| 確認の軸 | 対象数（自動集計） | 網羅・完了の条件 | 確認先 |
| --- | --- | --- | --- |
| **仕様の直接網羅** | 全 {need_count}`type == "spec"` 件 | すべての仕様に外部テスト項目が直接リンク | {ref}`未網羅の仕様 <sec-spec-gap>` ／ {ref}`仕様ごとの内訳 <sec-spec-list>` |
| **要求の直接網羅** | 全 {need_count}`type == "req"` 件 | すべての要求に外部テスト項目が直接リンク | {ref}`未網羅の要求 <sec-req-gap>` |
| **設計の直接網羅** | 要テスト {need_count}`type == "design" and design_test == "required"` 件（全 {need_count}`type == "design"` 件中） | `required` の設計に単体または外部テスト項目が直接リンク | {ref}`未網羅の設計 <sec-design-gap>` ／ {ref}`設計ごとの要否 <sec-design-list>` |
| **テスト実行と合否** | 全 {need_count}`type == "test"` 項目（記録済み結果：合格 {need_count}`type in ("unit_result", "external_result") and verdict == "passed"` ／ 不合格・エラー {need_count}`type in ("unit_result", "external_result") and verdict in ("failed", "error")` ／ 未実施 {need_count}`type in ("unit_result", "external_result") and verdict == "skipped"`） | 対象版・環境・実行回の全項目が `passed` | {ref}`未完の要求 <sec-open>` ／ {ref}`失敗・未実施の確認 <sec-failed>` |
| **トレーサビリティと整合性** | 実装 {need_count}`type == "impl"` 件・テスト仕様 {need_count}`type in ("unit_spec", "external_spec")` 件・観点 {need_count}`type == "test_view"` 件 | 本流リンク・必須観点・組み合わせ・省略理由・期待値に不備なし | {ref}`トレーサビリティ一覧 <sec-trace>` ／ {ref}`省略理由 <sec-audit-omissions>` ／ {ref}`詳細監査 <sec-audit-chain>` |

(sec-open)=
### 本流・テスト仕様・テスト結果が未完の要求

本流リンク・直接網羅・テスト仕様・観点組み合わせ・実行結果のいずれかに1つでも未完や不備がある要求を、最終結果としてここに集約します。

```{needtable}
:filter-func: audit_cases.find(open)
:columns: id;title as "未完の要求"
:filter_warning: 未完の要求はありません。本流・テスト仕様・テスト結果がすべて完了しています。
```

このページでは全項目を集計するため、Windows バッチや MATLAB、権限の検証に必要な環境がなく未実施（`skipped`）となった項目も、未完や未合格の一覧に反映されます。実行環境・判定の詳細は {doc}`results` で確認できます。

---

```{admonition} パート1：未検証箇所の確認（直接リンクの網羅性）
:class: important

**レビューで最初に確認する領域です。** 仕様・要求・要テスト設計の3軸それぞれについて、テスト項目からの直接リンク（`verifies`）が欠けている対象だけを抽出します。
該当がなければ直接リンクは網羅されています。裏付けとなる全件の内訳は {ref}`網羅性の内訳 <sec-breakdown>` で確認できます。
```

(sec-spec-gap)=
## 外部テスト項目がない仕様

**最初に、外部テストで検証されていない仕様を探します。** 同じ要求の別の仕様に項目があっても、未網羅の仕様はこの表に残ります。
該当がなければ全仕様に直接リンクがあります。テストの合否は {ref}`パート2 <sec-failed>` および {doc}`results` で確認します。

```{needtable}
:filter-func: audit_cases.find(spec_gap)
:columns: id;title as "未網羅の仕様";specifies as "要求"
:filter_warning: 外部テスト項目がない仕様はありません。
```

未網羅判定には、同じ要求の外部テスト仕様とその観点に属する項目の `verifies` だけを使います（単体テストは含めません）。
たとえば `TC_RECOVER` の検証対象に要求だけを残すと、要求の網羅を保ったまま再実行の仕様が未網羅になります。

(sec-req-gap)=
## 外部テスト項目がない要求

```{needtable}
:filter-func: audit_cases.find(req_gap)
:columns: id;title as "未網羅の要求";targets_back as "テスト仕様"
:filter_warning: 外部テスト項目がない要求はありません。
```

テスト仕様の `targets` は担当範囲を表します。要求の直接検証には、外部テスト項目の `verifies` に要求 ID を指定します。
仕様から親の要求にたどれるだけでは、要求を検証したことにはなりません。

(sec-design-gap)=
## テストが必要だが項目がない設計

`design_test` が `required` の設計に、単体または外部テスト項目が直接リンクしているか確認します。`optional` の設計は対象外です。

```{needtable}
:filter-func: audit_cases.find(design_gap)
:columns: id;title as "設計";test_reason as "必要な理由"
:filter_warning: テストが必要な設計にはすべて項目があります。
```

---

```{admonition} パート2：テスト実行状況の確認（失敗・未実施・未完）
:class: note

直接リンクが網羅されていても、テストが失敗・エラーまたは未実施であれば完了とみなしません。
ここでは対象版・環境・実行回に一致する結果をもとに、未合格・未実施の項目とテスト仕様を抽出します。個別の実行ログは {doc}`results` を確認してください。
```

(sec-failed)=
## 失敗または実行エラーのテスト項目

```{needtable}
:filter-func: audit_cases.find(failed)
:columns: id;checks as "テスト仕様";case_no as "No.";records_back as "テスト結果"
:filter_warning: 失敗または実行エラーのテスト項目はありません。
```

(sec-unknown)=
## 対象の結果がない、または重複・スキップされたテスト項目

対象版・環境・実行回に一致する結果が存在しない項目、結果が重複している項目、および未実施（`skipped`）の項目を表示します。

```{needtable}
:filter-func: audit_cases.find(unknown)
:columns: id;checks as "テスト仕様";case_no as "No.";records_back as "テスト結果"
:filter_warning: 結果の欠落・重複・スキップはありません。
```

(sec-pending)=
## テスト項目なし・結果なし・未合格のテスト仕様

上の未実施・失敗などを含むテスト仕様を、機能単位でまとめて確認できます。

```{needtable}
:filter-func: audit_cases.find(pending)
:columns: id;type_name as "種別";title as "テスト仕様";checks_back as "テスト項目"
:filter_warning: 未合格または項目なしのテスト仕様はありません。
```

---

```{admonition} パート3：網羅性の内訳とトレーサビリティ一覧
:class: tip

パート1・パート2の裏付けとなる全件一覧です。どの仕様・設計・実装をどのテスト項目が検証しているか、また要求から結果までのリンクのつながりをたどれます。
```

(sec-breakdown)=
## 網羅性の内訳（仕様・設計・実装ごとの検証状況）

(sec-spec-list)=
### 仕様ごとの検証項目

```{needtable}
:filter: type == "spec"
:columns: id;title as "仕様";specifies as "要求";verifies_back as "直接リンクした項目（全種別）"
```

逆リンクには単体テストも表示されます。パート1の「外部テスト項目がない仕様」の判定には、外部テスト項目の `verifies` だけを使います。

(sec-design-list)=
### 設計ごとのテスト要否と根拠

```{needtable}
:filter: type == "design"
:columns: id;design_test as "要否";test_reason as "判断の根拠";verifies_back as "直接リンクした項目"
```

`required` の設計は単体または外部テスト項目による直接リンクが必要です。`optional` は対象外ですが、設計から実装への追跡は要否にかかわらず必要です。

(sec-impl-list)=
### 実装ごとの直接検証

```{needtable}
:filter: type == "impl"
:columns: id;title as "構成要素";implements as "設計";verifies_back as "テスト項目"
```

(sec-trace)=
## トレーサビリティ一覧（要求から結果までの追跡）

要求から実装へは各行の「下流」、実装から要求へは「上流」の ID をたどります。テスト仕様は要求から、テスト結果はテスト項目からも参照できます。

### 本流の追跡

```{needtable}
:filter: type in ("req", "spec", "design", "impl")
:columns: id;type_name as "工程";title as "内容";links as "上流";links_back as "下流"
```

### テスト仕様に含まれる観点と項目

各機能のページで、節ごとに観点表とその直下の項目表を確認できます。
`matrix.py` の `AXES` が観点の選択肢、`PLAN` が機能別の必須の観点グループと組み合わせを定めます。

```{needtable}
:filter: type in ("unit_spec", "external_spec")
:columns: id;type_name as "種別";targets as "要求";in_spec_back as "テスト観点";checks_back as "テスト項目"
```

### 観点グループと対応する項目

```{needtable}
:filter: type == "test_view"
:columns: id;in_spec as "テスト仕様";viewpoint as "分類";technique as "技法";covers_back as "テスト項目"
```

### テスト項目から観点・検証対象・結果へ

```{needtable}
:filter: type == "test"
:columns: id;checks as "テスト仕様";covers as "観点";case_no as "No.";verifies as "検証対象";records_back as "テスト結果"
```

---

```{admonition} パート4：設計・計画・記述の整合性監査（詳細チェック）
:class: note

ここからは、リンク構造・適用表の計画・観点組み合わせ・項目記述に不備がないかを自動検証する詳細監査です。
問題がなければ各項目に不備がない旨のメッセージが表示されます。不備が出たカテゴリだけを確認してください。

- **4-1. 本流とリンク構造**：{ref}`本流の接続先 <sec-audit-chain>` ／ {ref}`親リンクと結果種別 <sec-audit-links>` ／ {ref}`検証対象の整合 <sec-audit-target>`
- **4-2. テスト仕様・観点・組み合わせ計画**：{ref}`未定義の要求 <sec-audit-untested>` ／ {ref}`適用表との差分 <sec-audit-levels>` ／ {ref}`必須観点 <sec-audit-views>` ／ {ref}`空の観点 <sec-audit-empty>` ／ {ref}`未所属項目 <sec-audit-orphan>` ／ {ref}`組み合わせ過不足 <sec-audit-items>`
- **4-3. 項目の記述・期待値・採番**：{ref}`観点値の不備 <sec-audit-values>` ／ {ref}`入力条件の不一致 <sec-audit-condition>` ／ {ref}`期待値の不備 <sec-audit-expectations>` ／ {ref}`項目 No. 不備 <sec-audit-number>`
```

```{rubric} 4-1. 本流とリンク構造の整合性
```

(sec-audit-chain)=
## 本流の接続先や実装の割り当てに不備がある要求・仕様・設計

```{needtable}
:filter-func: audit_cases.find(chain)
:columns: id;type_name as "工程";title as "内容"
:filter_warning: 本流の接続先や実装の割り当てに不備はありません。
```

(sec-audit-links)=
## 親リンクや結果の種別に不備がある要素

```{needtable}
:filter-func: audit_cases.find(links)
:columns: id;type_name as "種別";title as "内容"
:filter_warning: 親リンクや結果の種別に不備はありません。
```

(sec-audit-target)=
## 検証対象が要求の本流にないテスト項目

```{needtable}
:filter-func: audit_cases.find(target)
:columns: id;checks as "テスト仕様";verifies as "検証対象"
:filter_warning: 検証対象が要求の本流から外れている項目はありません。
```

```{rubric} 4-2. テスト仕様・観点・組み合わせ計画の整合性
```

(sec-audit-untested)=
## テスト仕様が1つもない要求

```{needtable}
:filter-func: audit_cases.find(untested)
:columns: id;title as "要求"
:filter_warning: テスト仕様がない要求はありません。
```

(sec-audit-levels)=
## 適用表にない要求、単体・外部のテスト仕様が不足・重複する要求

```{needtable}
:filter-func: audit_cases.find(levels)
:columns: id;title as "要求";targets_back as "テスト仕様"
:filter_warning: 適用表と単体・外部テスト仕様の構成に過不足・重複はありません。
```

(sec-audit-views)=
## 必須観点に不足・余分・重複があるテスト仕様

```{needtable}
:filter-func: audit_cases.find(views)
:columns: id;title as "テスト仕様";in_spec_back as "テスト観点"
:filter_warning: 必須観点の過不足・重複はありません。
```

(sec-audit-empty)=
## テスト項目がない観点

```{needtable}
:filter-func: audit_cases.find(empty)
:columns: id;in_spec as "テスト仕様";viewpoint as "分類"
:filter_warning: テスト項目がない観点はありません。
```

(sec-audit-orphan)=
## 観点に未所属または所属が不正なテスト項目

```{needtable}
:filter-func: audit_cases.find(orphan)
:columns: id;checks as "テスト仕様";covers as "観点";case_no as "No."
:filter_warning: 観点への所属に不備がある項目はありません。
```

(sec-audit-items)=
## 組み合わせに不足・余分・重複がある観点

該当する節の ID から星取り表を開けます。CLI では、星取り表の観点を上から順にたどったときの選択値を表示します。
たとえば E1-02 を取り除くと、入力行数と既存出力の組み合わせ `(1000, なし)` が不足します。

```{needtable}
:filter-func: audit_cases.find(items)
:columns: id;in_spec as "テスト仕様";title as "観点";covers_back as "テスト項目"
:filter_warning: 組み合わせの過不足・重複はありません。
```

(sec-audit-omissions)=
## 省略理由に不備がある観点

**{{ decision_summary }}**。各節の星取り表に並ぶ値を組み合わせて集計します。
理由付きの省略はテストの合格数に含めません。必須の組み合わせに項目がなければ、理由を書いても上の不足一覧に残ります。

理由の空欄、同じ候補の二重登録、必須との重複、節の範囲外の指定を抽出します。観点の ID から各節の設計理由を確認できます。

```{needtable}
:filter-func: audit_cases.find(omissions)
:columns: id;in_spec as "テスト仕様";title as "観点"
:filter_warning: 省略理由の未記入や組み合わせの指定に不備はありません。
```

```{rubric} 4-3. テスト項目の記述・期待値・採番の整合性
```

(sec-audit-values)=
## 観点値に未設定・範囲外・他の節の値がある項目

```{needtable}
:filter-func: audit_cases.find(values)
:columns: id;case_no as "No.";covers as "観点"
:filter_warning: 観点値に不備がある項目はありません。
```

(sec-audit-condition)=
## 観点値と入力条件が一致しない項目

項目詳細の入力条件は、項目表に並ぶ観点の選択値と補足から生成します。
手書きによる選択値の転記が残っていないかを確認します。期待値の妥当性はレビューの対象です。

```{needtable}
:filter-func: audit_cases.find(condition)
:columns: id;case_no as "No.";covers as "観点グループ";stimulus as "入力・テスト条件"
:filter_warning: 観点値と入力条件の不一致はありません。
```

(sec-audit-expectations)=
## 観測点別の期待値に不備がある項目

テスト仕様で定めた期待値欄の不足、別の仕様の欄の混入、実行回数と値の数の不一致を検出します。
CLI では項目 No. とフィールド名を確認できます。

```{needtable}
:filter-func: audit_cases.find(expectations)
:columns: id;case_no as "No.";checks as "テスト仕様";covers as "観点"
:filter_warning: 期待値の欄と実行回数に過不足はありません。
```

(sec-audit-number)=
## 項目 No. の重複・書式不備

```{needtable}
:filter-func: audit_cases.find(number)
:columns: id;case_no as "No.";checks as "テスト仕様"
:filter_warning: 項目 No. の重複や書式不備はありません。
```
