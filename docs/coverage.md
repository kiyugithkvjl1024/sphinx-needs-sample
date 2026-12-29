---
orphan: true
---

# トレーサビリティと網羅性

::::{dropdown} 本書の概要・確認手順・関連文書を開く

本書は、上流4文書（要求仕様書 {doc}`requirements`・仕様書 {doc}`spec`・設計書 {doc}`design`・実装対応表 {doc}`implementation`）、テスト仕様書（{doc}`index`）、およびテスト実行結果（{doc}`results`）を対象に、トレーサビリティと網羅性を確認・監査するための独立した参照文書である。

:::{dropdown} 確認手順と関連文書

- **確認手順**: {ref}`sec-summary` → {ref}`sec-action` → {ref}`sec-priority` → {ref}`sec-rules` の順に全体の充足状況を確認し、詳細は {ref}`sec-more` の各調査資料へ進む。
- **関連文書**: 要求仕様書は {doc}`requirements`、仕様書は {doc}`spec`、設計書は {doc}`design`、実装対応表は {doc}`implementation`、テスト仕様書は {doc}`index`、テスト実行記録は {doc}`results` を参照する。

:::

::::

(sec-summary)=
## 判定

:::{dropdown} 網羅性の判定結果を開く

```{container} verdict
<!-- 監査結果から生成する。 -->
```

:::

(sec-action)=
## 処置が必要なもの

::::{dropdown} 処置が必要な項目の概要と内訳を開く

監査で検出した未充足・要確認事項の内訳を示す。

:::{dropdown} 処置が必要な項目の内訳

```{container} actions
<!-- 監査結果から生成する。 -->
```

:::

::::

(sec-waivers)=
### 理由つきの省略・対象外

::::{dropdown} 理由つきの省略・対象外の概要と内訳を開く

合格には数えない。残るリスク、代替確認、見直し条件は {doc}`omissions` に記載する。

:::{dropdown} 省略・対象外の内訳

```{container} waivers
<!-- 監査結果から生成する。 -->
```

:::

::::

(sec-priority)=
## 優先度別の仕様

::::{dropdown} 優先度別の仕様とテスト結果を開く

各仕様に直接つながる外部テスト項目があるかと、その項目のテスト結果を分けて数える。優先度の基準は {doc}`spec` に示す。

:::{dropdown} 優先度別の仕様・テスト結果の内訳

```{container} priority-table
<!-- 監査結果から生成する。 -->
```

:::

::::

(sec-rules)=
## 網羅の規則と段ごとの件数

::::{dropdown} 網羅の規則と工程別の件数を開く

このプロジェクトの網羅とは、実線の関係をすべて満たすことである。

:::{dropdown} 網羅の規則と工程別の件数内訳

```{container} trace-rules
<!-- 監査結果から生成する。 -->
```

:::

::::

(sec-more)=
## 調査・監査用の資料

::::{dropdown} 調査・監査用の資料一覧を開く

変更時の再確認項目は {doc}`changes`、影響範囲の追跡は {doc}`explore`、全仕様の対応台帳は {doc}`ledger`、AI 指摘の対応記録は {doc}`ai_review` を参照する。

:::{dropdown} 目的別の資料案内表

```{table}
:class: coverage-table guide-list

| 知りたいこと | 資料 |
|---|---|
| 変更で再確認が必要な項目 | {doc}`changes` |
| 1件の要求・仕様・項目がどこに影響するか | {doc}`explore` |
| 全仕様の設計・実装・テスト項目・テスト結果 | {doc}`ledger` |
| AI が挙げた食い違いと採用後の対応記録 | {doc}`ai_review` |
```

:::

::::

```{toctree}
:hidden:

omissions
changes
explore
ledger
ai_review
```
