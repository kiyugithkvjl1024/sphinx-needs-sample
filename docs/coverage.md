# トレーサビリティと網羅性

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

テスト仕様に直接つながる外部テスト項目があるかと、その項目のテスト結果を分けて数える。優先度の基準は {doc}`spec` に示す。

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
| 要求・仕様・テストの記述の食い違い（AI の候補、採否は未判定） | {doc}`ai_review` |
```

```{toctree}
:hidden:

omissions
changes
explore
ledger
ai_review
```
