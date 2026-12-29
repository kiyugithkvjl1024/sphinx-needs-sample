---
orphan: true
---

# 省略・対象外の記録

## 組み合わせの省略

```{waiver} 空・1文字からの2回の1字削除
:id: WV_BACK
:waives: TV_BACK
:omits: 削除前の表示=空|1文字; 削除回数=2回
:reason: 1回目で空になり、2回目は空からの1回と同じになる。
:risk: 空の表示を続けて削除したときだけ現れる不具合は検出できない。
:alternative: 空からの1回を E1-01、1文字からの1回を E1-02 で確認する。
:review_when: 1字削除の処理が、削除前の回数に依存するようになったとき。
:approval: 未承認
```

```{waiver} 除算以外での右辺0
:id: WV_RIGHT_ZERO
:waives: TV_OPERATION
:omits: 演算=加算|減算|乗算; 右辺=0
:reason: 0を特別に扱うのは除算だけである。
:risk: 加算・減算・乗算で、右辺が0のときだけ結果を誤る不具合は検出できない。
:alternative: 3演算の結果を E2-01〜E2-03 で確認する。
:review_when: 除算以外でも右辺の値によって処理を分けるようになったとき。
:approval: 未承認
```

## 関連文書

- {doc}`テスト仕様書 <index>`
