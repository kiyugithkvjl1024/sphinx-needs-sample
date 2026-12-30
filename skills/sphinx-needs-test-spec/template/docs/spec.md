---
orphan: true
---

# 電卓の仕様書

## 式の編集

```{spec} 1字削除は、式の末尾の1文字だけを取り除く
:id: SP_BACK
:specifies: REQ_EDIT
```

## 計算

```{spec} 加算の結果を表示する
:id: SP_ADD
:specifies: REQ_CALC
```

```{spec} 減算は、左辺から右辺を引いた結果を表示する
:id: SP_SUB
:specifies: REQ_CALC
```

```{spec} 乗算の結果を表示する
:id: SP_MUL
:specifies: REQ_CALC
```

```{spec} 除算は、左辺を右辺で割った結果を表示する
:id: SP_DIV
:specifies: REQ_CALC
```

```{spec} 右辺が0の除算では DivisionByZero を表示する
:id: SP_ZERO
:specifies: REQ_CALC
```

```{spec} 整数・演算子・整数の形でない式では InvalidExpression を表示する
:id: SP_FORMAT
:specifies: REQ_CALC
```

```{spec} 5桁以上の整数を含む式では InvalidExpression を表示する
:id: SP_LIMIT
:specifies: REQ_CALC

桁数の上限は依頼に指定がない。4桁までと仮定した。
```

```{spec} 計算できた式だけを、履歴の末尾に1行追記する
:id: SP_HISTORY
:specifies: REQ_CALC
```

## 一括計算

```{spec} ファイルの式を上から順に計算し、結果を同じ順に1行ずつ表示する
:id: SP_ORDER
:specifies: REQ_BATCH
```

```{spec} 計算できない式があっても、残りの式を計算する
:id: SP_CONTINUE
:specifies: REQ_BATCH
```

## 関連文書

- {doc}`要求仕様書 <requirements>`
- {doc}`テスト仕様書 <index>`
