---
orphan: true
---

# 電卓の設計書

## 表示と履歴の更新

```{design} キーを1つずつ処理し、表示と履歴を更新する
:id: DS_PRESS
:designs: SP_BACK, SP_HISTORY
:design_test: optional
:test_reason: 表示と履歴を外部から確認できる。

計算できない式では、履歴を開かずにエラー名を表示する。
```

## 一括計算

```{design} ファイルの1行を、1回のキー操作として処理する
:id: DS_FILE
:designs: SP_ORDER, SP_CONTINUE
:design_test: optional
:test_reason: 式ごとの表示と履歴を外部から確認できる。

行の末尾に = を足し、画面で式を入力したときと同じ処理を呼び出す。
```

## 式の検査と計算

```{design} 式全体を照合してから計算する
:id: DS_EVALUATE
:designs: SP_ADD, SP_SUB, SP_MUL, SP_DIV, SP_ZERO, SP_FORMAT, SP_LIMIT
:design_test: required
:test_reason: 桁数の境界を画面から総当たりせず、検査する関数で左右を切り分ける。

整数1〜4桁、演算子1個、整数1〜4桁の順に照合し、除数を検査してから計算する。
```

## 関連文書

- {doc}`仕様書 <spec>`
- {doc}`テスト仕様書 <index>`
