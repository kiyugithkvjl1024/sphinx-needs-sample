# 電卓のテスト仕様書

## 対象

キー操作で式を編集し、計算結果を表示する電卓コマンド。

(common-settings)=
## 共通設定

項目表に書かない条件と「—」は、次の値とする。

{{ common_settings }}

## 関連文書

- {doc}`要求仕様書 <requirements>`
- {doc}`仕様書 <spec>`
- {doc}`設計書 <design>`
- {doc}`省略・対象外の記録 <omissions>`
- {doc}`テスト報告書 <report>`
- {doc}`トレーサビリティと網羅性 <coverage>`

```{toctree}
:hidden:
:caption: 単体テスト仕様

features/evaluate
```

```{toctree}
:hidden:
:caption: 外部テスト仕様

features/edit
features/calculate
features/batch
```

```{toctree}
:hidden:
:caption: テスト項目

items
```
