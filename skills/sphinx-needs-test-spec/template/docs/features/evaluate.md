# U1　式の検査（単体テスト）

```{unit_spec} 式の検査
:id: UT_EVALUATE
:targets: REQ_CALC
```

## 桁数の境界

```{test_view} 桁数の境界
:id: TV_DIGITS
:in_spec: UT_EVALUATE
:purpose: 左辺と右辺の桁数を別々に制限することを確認する。
:points: 上限に対する桁数=両辺とも上限|左辺だけ超過|右辺だけ超過
:reason: 片側だけを超過させ、左右どちらの検査が漏れても検出できるようにする。上限ちょうどの式は、制限が厳しすぎないことの対照とする。

4桁と5桁の整数を組み合わせた式を計算し、戻り値または例外を確認する。
```

## 関連文書

- {doc}`要求仕様書 <../requirements>`
- {doc}`設計書 <../design>`
- {doc}`テスト仕様書 <../index>`
