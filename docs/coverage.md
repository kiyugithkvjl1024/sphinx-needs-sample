---
orphan: true
---

# トレーサビリティと網羅性

::::{dropdown} 概要

{doc}`要求 <requirements>` から {doc}`仕様 <spec>`・{doc}`設計 <design>`・{doc}`実装 <implementation>` までのつながりと、{doc}`テスト仕様書 <index>`・{doc}`テスト報告書 <report>` による網羅性を監査する。

:::{dropdown} 確認手順・関連文書

- **確認手順**: {ref}`sec-summary` → {ref}`sec-action` → {ref}`sec-priority` → {ref}`sec-rules` の順に確認し、詳細は {ref}`sec-more` へ進む。
- **関連文書**: {doc}`要求仕様書 <requirements>`・{doc}`仕様書 <spec>`・{doc}`設計書 <design>`・{doc}`実装対応表 <implementation>`・{doc}`テスト仕様書 <index>`・{doc}`テスト報告書 <report>`

:::

::::

(sec-summary)=
## 判定

:::{dropdown} 1. 判定

```{container} verdict
<!-- 監査結果から生成する。 -->
```

:::

(sec-action)=
## 処置が必要なもの

::::{dropdown} 2. 処置が必要なもの

:::{dropdown} 内訳

```{container} actions
<!-- 監査結果から生成する。 -->
```

:::

::::

(sec-waivers)=
### 理由つきの省略・対象外

::::{dropdown} 2.1. 省略・対象外

合格には数えない。リスク・代替確認・見直し条件は {doc}`omissions` を参照する。

:::{dropdown} 2.1.1. 内訳

```{container} waivers
<!-- 監査結果から生成する。 -->
```

:::

::::

(sec-priority)=
## 優先度別の仕様

::::{dropdown} 3. 優先度別の仕様

仕様に直接つながる外部テスト項目の有無と実行結果を分けて集計する。優先度の基準は {doc}`仕様書 <spec>` を参照する。

:::{dropdown} 3.1. 内訳

```{container} priority-table
<!-- 監査結果から生成する。 -->
```

:::

::::

(sec-rules)=
## 網羅の規則と段ごとの件数

::::{dropdown} 4. 網羅の規則と件数

実線の関係をすべて満たすことを網羅とする。

:::{dropdown} 4.1. 工程別件数

```{container} trace-rules
<!-- 監査結果から生成する。 -->
```

:::

::::

(sec-more)=
## 調査・監査用の資料

::::{dropdown} 5. 調査・監査資料

:::{dropdown} 5.1. 資料案内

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
