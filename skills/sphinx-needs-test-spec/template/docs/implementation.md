---
orphan: true
---

# 電卓の実装対応表

## 電卓コマンド

```{impl} 表示と履歴の更新
:id: IMP_PRESS
:implements: DS_PRESS

{download}`tool/calc.py <../tool/calc.py>` の `press`
```

```{impl} 式の検査と計算
:id: IMP_EVALUATE
:implements: DS_EVALUATE

{download}`tool/calc.py <../tool/calc.py>` の `evaluate`
```

```{impl} 一括計算
:id: IMP_FILE
:implements: DS_FILE

{download}`tool/calc.py <../tool/calc.py>` の `press_file`
```

## 関連文書

- {doc}`設計書 <design>`
- {doc}`テスト仕様書 <index>`
