# 電卓のテスト項目

## U1　式の検査

```{test} 両辺が4桁
:id: TC_DIGITS_MAX
:case_no: U1-01
:covers: TV_DIGITS
:verifies: DS_EVALUATE
:marks: 上限に対する桁数=両辺とも上限
:expression: 9999+9999
:exp_return: 19998
```

```{test} 左辺が5桁
:id: TC_DIGITS_LEFT
:case_no: U1-02
:covers: TV_DIGITS
:verifies: DS_EVALUATE
:marks: 上限に対する桁数=左辺だけ超過
:expression: 10000+2
:exp_return: InvalidExpression
```

```{test} 右辺が5桁
:id: TC_DIGITS_RIGHT
:case_no: U1-03
:covers: TV_DIGITS
:verifies: DS_EVALUATE
:marks: 上限に対する桁数=右辺だけ超過
:expression: 8+10000
:exp_return: InvalidExpression
```

## E1　式の編集

```{test} 空の表示から1回
:id: TC_BACK_EMPTY
:case_no: E1-01
:covers: TV_BACK
:verifies: SP_BACK
:marks: 削除前の表示=空; 削除回数=1回
:keys: ⌫
:history: 0
:exp_display: 空
:exp_history: 0
:exp_exit: 0
```

```{test} 1文字の表示から1回
:id: TC_BACK_ONE
:case_no: E1-02
:covers: TV_BACK
:verifies: SP_BACK
:marks: 削除前の表示=1文字; 削除回数=1回
:keys: 8⌫
:history: 0
:exp_display: 空
:exp_history: 0
:exp_exit: 0
```

```{test} 複数文字の表示から1回
:id: TC_BACK_LAST
:case_no: E1-03
:covers: TV_BACK
:verifies: SP_BACK
:marks: 削除前の表示=複数文字; 削除回数=1回
:keys: 8+2⌫
:history: 0
:exp_display: 8+
:exp_history: 0
:exp_exit: 0
```

```{test} 複数文字の表示から2回
:id: TC_BACK_TWICE
:case_no: E1-04
:covers: TV_BACK
:verifies: REQ_EDIT, SP_BACK
:marks: 削除前の表示=複数文字; 削除回数=2回
:keys: 8+2⌫⌫
:history: 0
:exp_display: 8
:exp_history: 0
:exp_exit: 0
```

## E2　計算

```{test} 加算
:id: TC_ADD
:case_no: E2-01
:covers: TV_OPERATION
:verifies: REQ_CALC, SP_ADD, SP_HISTORY
:left: 8
:operator: 加算
:right: 2
:history: 1
:exp_display: 10
:exp_history: 2
:exp_exit: 0
```

```{test} 減算
:id: TC_SUB
:case_no: E2-02
:covers: TV_OPERATION
:verifies: SP_SUB
:left: 8
:operator: 減算
:right: 2
:history: 1
:exp_display: 6
:exp_history: 2
:exp_exit: 0
```

```{test} 乗算
:id: TC_MUL
:case_no: E2-03
:covers: TV_OPERATION
:verifies: SP_MUL
:left: 8
:operator: 乗算
:right: 2
:history: 1
:exp_display: 16
:exp_history: 2
:exp_exit: 0
```

```{test} 除算
:id: TC_DIV
:case_no: E2-04
:covers: TV_OPERATION
:verifies: SP_DIV
:left: 8
:operator: 除算
:right: 2
:history: 1
:exp_display: 4
:exp_history: 2
:exp_exit: 0
```

```{test} 右辺が0の除算
:id: TC_DIV_ZERO
:case_no: E2-05
:covers: TV_OPERATION
:verifies: SP_ZERO, SP_HISTORY
:left: 8
:operator: 除算
:right: 0
:history: 1
:exp_display: DivisionByZero
:exp_history: 1
:exp_exit: 0
```

```{test} 右辺がない式
:id: TC_NO_RIGHT
:case_no: E2-06
:covers: TV_INVALID
:verifies: SP_FORMAT
:marks: 式の不備=右辺の欠落
:expression: 8+
:history: 1
:exp_display: InvalidExpression
:exp_history: 1
:exp_exit: 0
```

```{test} 左辺が5桁の式
:id: TC_TOO_LONG
:case_no: E2-07
:covers: TV_INVALID
:verifies: SP_LIMIT
:marks: 式の不備=桁数の超過
:expression: 10000+2
:history: 1
:exp_display: InvalidExpression
:exp_history: 1
:exp_exit: 0
```

## E3　一括計算

```{test} 計算できる式だけのファイル
:id: TC_FILE_ALL
:case_no: E3-01
:covers: TV_BATCH
:verifies: SP_ORDER
:marks: 計算できない式の位置=なし
:file: 計算できる式だけ
:history: 0
:exp_rows: 10、6、16
:exp_history: 3
:exp_exit: 0
```

```{test} 途中に計算できない式があるファイル
:id: TC_FILE_INVALID
:case_no: E3-02
:covers: TV_BATCH
:verifies: REQ_BATCH, SP_ORDER, SP_CONTINUE
:marks: 計算できない式の位置=途中
:file: 途中に計算できない式
:history: 0
:exp_rows: 10、InvalidExpression、16
:exp_history: 2
:exp_exit: 0
```
