# E1　式の入力と出力先の選択（外部テスト仕様）

```{external_spec} 式の入力と出力先の選択
:id: TS_INPUT
:layout: focus
:targets: REQ_INPUT

電卓画面で式と出力先を指定する操作の外部テスト仕様である。
```

## 数字入力

```{test_view} 数字入力
:id: TV_DIGIT
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

数字キーを単発または連続で押し、入力順と先頭ゼロを含む式表示を確認する。
```

**観点表**　{{ TV_DIGIT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DIGIT)
:sort: case_no
```

## 演算キー

```{test_view} 演算キー
:id: TV_OPERATOR
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

数字入力後に四則演算キーを押し、入力した演算子に対応する式表示を確認する。
```

**観点表**　{{ TV_OPERATOR }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_OPERATOR)
:sort: case_no
```

## 1字削除

```{test_view} 1字削除
:id: TV_DELETE
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

空・1文字・複数文字の表示で削除キーを押し、操作回数に応じた式表示を確認する。
```

**観点表**　{{ TV_DELETE }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DELETE)
:sort: case_no
```

## 全消去

```{test_view} 全消去
:id: TV_CLEAR
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

空・1文字・複数文字の表示でクリアキーを押し、操作後の式表示を確認する。
```

**観点表**　{{ TV_CLEAR }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_CLEAR)
:sort: case_no
```

## ファイル選択の確定と中止

```{test_view} ファイル選択の確定と中止
:id: TV_PICK
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

保存先の参照で別名を確定した場合とキャンセルした場合について、出力先欄の値を確認する。
```

**観点表**　{{ TV_PICK }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
```

## 入力不備の通知

```{test_view} 入力不備の通知
:id: TV_REJECT
:layout: focus
:in_spec: TS_INPUT
:viewpoint: fault_response
:technique: error_guessing

不正な式で生成を指示したとき、拒否理由に応じた通知と入力式の保持を確認する。
```

**観点表**　{{ TV_REJECT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
```

項目 No. から詳細を開ける。実行環境と判定は {doc}`../results` に記載する。
