---
orphan: true
---

# トレーサビリティと網羅性

本書は、四則演算モデル生成ツールの正式な仕様書（{doc}`spec`）とテスト仕様書（{doc}`index`）、およびテスト実行結果（{doc}`results`）を対象に、トレーサビリティと網羅性を確認・監査するための独立した参照文書である。

- **確認手順**: {ref}`sec-summary` → {ref}`sec-action` → {ref}`sec-priority` → {ref}`sec-rules` の順に全体の充足状況を確認し、詳細は {ref}`sec-more` の各調査資料へ進む。
- **関連文書**: 仕様書本体は {doc}`spec`、テスト仕様書本体は {doc}`index`、テスト実行記録は {doc}`results` を参照する。

(sec-summary)=
## 判定

```{container} verdict
<!-- 監査結果から生成する。 -->
```

(sec-action)=
## 処置が必要なもの

```{container} actions
<!-- 監査結果から生成する。 -->
```

(sec-waivers)=
### 理由つきの省略・対象外

合格には数えない。残るリスク、代替確認、見直し条件は {doc}`omissions` に記載する。

```{container} waivers
<!-- 監査結果から生成する。 -->
```

(sec-priority)=
## 優先度別の仕様

各仕様に直接つながる外部テスト項目があるかと、その項目のテスト結果を分けて数える。優先度の基準は {doc}`spec` に示す。

```{container} priority-table
<!-- 監査結果から生成する。 -->
```

(sec-rules)=
## 網羅の規則と段ごとの件数

このプロジェクトの網羅とは、下図の実線の関係をすべて満たすことである。

```{container} trace-rules
<!-- 監査結果から生成する。 -->
```

(sec-more)=
## 調査・監査用の資料

```{table}
:class: coverage-table guide-list

| 知りたいこと | 資料 |
|---|---|
| 変更で再確認が必要な項目 | {doc}`changes` |
| 1件の要求・仕様・項目がどこに影響するか | {doc}`explore` |
| 全仕様の設計・実装・テスト項目・テスト結果 | {doc}`ledger` |
| AI が挙げた食い違いと採用後の対応記録 | {doc}`ai_review` |
```

```{toctree}
:hidden:

omissions
changes
explore
ledger
ai_review
```
