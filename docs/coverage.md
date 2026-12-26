# トレーサビリティと網羅性

(sec-summary)=
## 全体の判定

```{container} coverage-overview
<!-- coverage_overview.py が監査時に採用した結果を表示します。 -->
```

テスト項目がそろっていても、すべて合格するまで検証は未完です。項目 No. から入力条件と期待値を、実行記録から未実施の理由や実行環境を確認できます。

**根拠を調べる**　{ref}`実行状況 <sec-execution>` ／ {ref}`直接リンクの不足 <sec-gaps>` ／ {ref}`対象別の内訳 <sec-breakdown>` ／ {ref}`要求から実装・結果まで <sec-trace>` ／ {ref}`詳細監査 <sec-audit>`

(sec-execution)=
## 実行状況と未完の要求

{doc}`results` に記載された対象版・環境・実行回に一致する結果を項目ごとに1件だけ採用します。環境の制約による未実施も未完に含めます。

(sec-open)=
### 未完の要求

リンクをたどって、未合格の項目や設計上の不備が影響する要求を示します。親が不明で要求までたどれない要素は、{ref}`親リンクの監査 <sec-audit-links>` で確認します。

```{needtable}
:style: table
:filter-func: audit_cases.find(open)
:columns: id;title as "未完の要求"
:filter_warning: 不備や未合格の項目に結び付く要求はありません。
```

(sec-failed)=
### 不合格または実行エラーのテスト項目

```{needtable}
:style: table
:filter-func: audit_cases.find(failed)
:columns: case_no as "No.";id;title as "テスト項目";records_back as "テスト結果"
:filter_warning: 不合格または実行エラーのテスト項目はありません。
```

(sec-unknown)=
### 対象の結果がない項目・結果の重複・未実施

「テスト結果」列には履歴を含むすべてのリンクを表示します。対象の結果がない場合と、実行を見送った記録がある場合の違いは {ref}`全体の判定 <sec-summary>` で確認できます。

```{needtable}
:style: table
:filter-func: audit_cases.find(unknown)
:columns: case_no as "No.";id;title as "テスト項目";records_back as "テスト結果"
:filter_warning: 結果の欠落・重複・未実施はありません。
```

(sec-pending)=
### テスト項目なし・結果なし・未合格のテスト仕様

上記の未実施・不合格などを含むテスト仕様を、機能単位でまとめて確認できます。

```{needtable}
:style: table
:filter-func: audit_cases.find(pending)
:columns: id;type_name as "種別";title as "テスト仕様";targets as "要求"
:filter_warning: 未合格またはテスト項目なしのテスト仕様はありません。
```

(sec-gaps)=
## 直接リンクが不足している対象

仕様と要求は別々に判定します。対象に直接結び付いたテスト項目があるかを確認し、実行結果は問いません。

(sec-spec-gap)=
### 外部テスト項目がない仕様

同じ要求の別の仕様にテスト項目があっても、未網羅の仕様はこの表に残ります。

```{needtable}
:style: table
:filter-func: audit_cases.find(spec_gap)
:columns: id;title as "未網羅の仕様";specifies as "要求"
:filter_warning: 外部テスト項目がない仕様はありません。
```

未網羅の判定には、同じ要求の外部テスト仕様とその観点に属するテスト項目の `verifies` だけを使います（単体テストは含めません）。
たとえば E2-01（`TC_ADD`）から `SP_ADD` へのリンクだけを外すと、要求の網羅を保ったまま加算の仕様が未網羅になります。

(sec-req-gap)=
### 外部テスト項目がない要求

```{needtable}
:style: table
:filter-func: audit_cases.find(req_gap)
:columns: id;title as "未網羅の要求";targets_back as "テスト仕様"
:filter_warning: 外部テスト項目がない要求はありません。
```

テスト仕様の `targets` は担当範囲を表します。要求の直接検証には、外部テスト項目の `verifies` に要求 ID を指定します。
仕様から親の要求までたどれるだけでは、要求を検証したことにはなりません。

(sec-design-gap)=
### テストが必要だが項目がない設計

`design_test` が `required` の設計に、単体テストまたは外部テストの項目が直接リンクしているかを確認します。`optional` の設計は対象外です。

```{needtable}
:style: table
:filter-func: audit_cases.find(design_gap)
:columns: id;title as "設計";test_reason as "必要な理由"
:filter_warning: テストが必要な設計にはすべて項目があります。
```

(sec-breakdown)=
## 対象別の内訳

(sec-spec-list)=
### 仕様ごとの検証項目

```{needtable}
:filter: type == "spec"
:columns: id;title as "仕様";specifies as "要求";verifies_back as "直接リンクした項目（全種別）"
```

この表の「直接リンクした項目（全種別）」には単体テストも含まれます。ただし、仕様の網羅判定には外部テストだけを使います。各 ID から項目の条件と結果へのリンクを確認できます。

(sec-req-list)=
### 要求ごとの検証項目

```{needtable}
:filter: type == "req"
:columns: id;title as "要求";verifies_back as "直接リンクした項目（全種別）"
```

要求と仕様の両方に直接リンクした項目は、それぞれの内訳に表示されます。

(sec-design-list)=
### 設計ごとのテスト要否と根拠

```{needtable}
:filter: type == "design"
:columns: id;design_test as "要否";test_reason as "判断の根拠";verifies_back as "直接リンクした項目"
```

`required` の設計には、単体テストまたは外部テストの項目による直接リンクが必要です。`optional` は直接網羅の対象外ですが、設計から実装への追跡は要否にかかわらず必要です。

(sec-impl-list)=
### 実装ごとの直接検証

実装への直接リンクは参考情報です。実装については本流の接続を監査対象とし、直接網羅の分母には含めません。

```{needtable}
:filter: type == "impl"
:columns: id;title as "構成要素";implements as "設計";verifies_back as "テスト項目"
```

(sec-trace)=
## 要求から実装・結果までの追跡

要求から実装へは各行の「下流」、実装から要求へは「上流」の ID をたどります。テスト仕様は要求から、テスト結果はテスト項目からも参照できます。

### 本流の追跡

```{needtable}
:filter: type in ("req", "spec", "design", "impl")
:columns: id;type_name as "工程";title as "内容";links as "上流";links_back as "下流"
```

### テスト仕様に含まれる観点と項目

各機能のページで、節ごとに観点表（星取り表）とその直下の項目表を確認できます。
`matrix.py` の `AXES` が観点の選択肢、`PLAN` が機能ごとに必須の観点グループと組み合わせを定めます。

```{needtable}
:filter: type in ("unit_spec", "external_spec")
:columns: id;type_name as "種別";targets as "要求";in_spec_back as "テスト観点";checks_back as "テスト項目"
```

### 観点グループと対応する項目

```{needtable}
:filter: type == "test_view"
:columns: id;in_spec as "テスト仕様";viewpoint as "分類";technique as "技法";covers_back as "テスト項目"
```

(sec-case-list)=
### テスト項目から観点・検証対象・結果へ

```{needtable}
:filter: type == "test"
:columns: case_no as "No.";id;checks as "テスト仕様";covers as "観点";verifies as "検証対象";records_back as "テスト結果"
```

(sec-audit)=
## 詳細監査

{ref}`本流とリンク <sec-audit-structure>` ／ {ref}`テスト計画 <sec-audit-plan>` ／ {ref}`項目と期待値 <sec-audit-description>` ／ {ref}`全体の判定に戻る <sec-summary>`

(sec-audit-structure)=
### 本流とリンク

(sec-audit-chain)=
#### 本流の接続先や実装の割り当てに不備がある要求・仕様・設計

```{needtable}
:style: table
:filter-func: audit_cases.find(chain)
:columns: id;type_name as "工程";title as "内容"
:filter_warning: 本流の接続先や実装の割り当てに不備はありません。
```

(sec-audit-links)=
#### 親リンクや結果の種別に不備がある要素

```{needtable}
:style: table
:filter-func: audit_cases.find(links)
:columns: id;type_name as "種別";title as "内容"
:filter_warning: 親リンクや結果の種別に不備はありません。
```

(sec-audit-target)=
#### 検証対象が要求の本流にないテスト項目

```{needtable}
:style: table
:filter-func: audit_cases.find(target)
:columns: id;checks as "テスト仕様";verifies as "検証対象"
:filter_warning: 検証対象が要求の本流から外れている項目はありません。
```

(sec-audit-decision)=
#### テスト要否または根拠に不備がある設計

```{needtable}
:style: table
:filter-func: audit_cases.find(decision)
:columns: id;design_test as "要否";test_reason as "判断の根拠"
:filter_warning: すべての設計にテスト要否と根拠が記入されています。
```

(sec-audit-plan)=
### テスト計画と組み合わせ

(sec-audit-untested)=
#### テスト仕様が1つもない要求

```{needtable}
:style: table
:filter-func: audit_cases.find(untested)
:columns: id;title as "要求"
:filter_warning: テスト仕様がない要求はありません。
```

(sec-audit-levels)=
#### 適用表にない要求や、単体・外部テスト仕様に過不足・重複がある要求

```{needtable}
:style: table
:filter-func: audit_cases.find(levels)
:columns: id;title as "要求";targets_back as "テスト仕様"
:filter_warning: 適用表と単体・外部テスト仕様の構成に過不足・重複はありません。
```

(sec-audit-views)=
#### 必須観点に不足・余分・重複があるテスト仕様

```{needtable}
:style: table
:filter-func: audit_cases.find(views)
:columns: id;title as "テスト仕様";in_spec_back as "テスト観点"
:filter_warning: 必須観点の過不足・重複はありません。
```

(sec-audit-empty)=
#### テスト項目がない観点

```{needtable}
:style: table
:filter-func: audit_cases.find(empty)
:columns: id;in_spec as "テスト仕様";viewpoint as "分類"
:filter_warning: テスト項目がない観点はありません。
```

(sec-audit-orphan)=
#### 観点に未所属または所属が不正なテスト項目

```{needtable}
:style: table
:filter-func: audit_cases.find(orphan)
:columns: id;checks as "テスト仕様";covers as "観点";case_no as "No."
:filter_warning: 観点への所属に不備がある項目はありません。
```

(sec-audit-items)=
#### 組み合わせに不足・余分・重複がある観点

該当する節の ID から観点表を開けます。CLI では、観点表の観点を上から順にたどったときの選択値を表示します。
たとえば E2-02 を取り除くと、演算と右辺の組み合わせ `(減算, 2)` が不足します。

```{needtable}
:style: table
:filter-func: audit_cases.find(items)
:columns: id;in_spec as "テスト仕様";title as "観点";covers_back as "テスト項目"
:filter_warning: 組み合わせの過不足・重複はありません。
```

(sec-audit-omissions)=
#### 省略理由に不備がある観点

**{{ decision_summary }}**。各節の観点表に並ぶ値を組み合わせて集計します。
理由付きの省略はテストの合格数に含めません。必須の組み合わせにテスト項目がなければ、省略理由を記入しても上記の不足一覧に残ります。

省略理由の未記入、同じ候補の二重登録、必須との重複、節の範囲外の指定を抽出します。観点の ID から各節の設計理由を確認できます。

```{needtable}
:style: table
:filter-func: audit_cases.find(omissions)
:columns: id;in_spec as "テスト仕様";title as "観点"
:filter_warning: 省略理由の未記入や組み合わせの指定に不備はありません。
```

(sec-audit-description)=
### 項目と期待値

(sec-audit-values)=
#### 観点値に未設定・範囲外・他の節の値が含まれる項目

```{needtable}
:style: table
:filter-func: audit_cases.find(values)
:columns: id;case_no as "No.";covers as "観点"
:filter_warning: 観点値に不備がある項目はありません。
```

(sec-audit-condition)=
#### 観点値と入力条件が一致しない項目

項目詳細の入力条件は、共通設定を含む元の観点値と項目の補足から生成します。
選択値の手動転記が残っていないかを確認します。なお、期待値の妥当性はレビューの対象です。

```{needtable}
:style: table
:filter-func: audit_cases.find(condition)
:columns: id;case_no as "No.";covers as "観点グループ";stimulus as "入力・テスト条件"
:filter_warning: 観点値と入力条件の不一致はありません。
```

(sec-audit-expectations)=
#### 観測点別の期待値に不備がある項目

テスト仕様で定めた期待値欄の不足、別の仕様の欄の混入、実行回数と値の数の不一致を検出します。
CLI では項目 No. とフィールド名を確認できます。

```{needtable}
:style: table
:filter-func: audit_cases.find(expectations)
:columns: id;case_no as "No.";checks as "テスト仕様";covers as "観点"
:filter_warning: 期待値欄の過不足や実行回数との不一致はありません。
```

(sec-audit-number)=
#### 項目 No. の重複・書式不備

```{needtable}
:style: table
:filter-func: audit_cases.find(number)
:columns: id;case_no as "No.";checks as "テスト仕様"
:filter_warning: 項目 No. の重複や書式不備はありません。
```

{ref}`全体の判定に戻る <sec-summary>`
