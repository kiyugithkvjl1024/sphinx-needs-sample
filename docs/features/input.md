# E1　式の入力と出力先の選択（外部テスト仕様）

```{external_spec} 式の入力と出力先の選択
:id: TS_INPUT
:layout: focus
:targets: REQ_INPUT

電卓画面で式と出力先を指定する操作の外部テスト仕様である。
```

## 式の編集

```{test_view} 式の編集
:id: TV_KEYS
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

数字と演算子の入力、削除、クリアの各操作後に、表示された式を確認する。
```

**観点表**　{{ TV_KEYS }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_KEYS)
:sort: case_no
```

## ファイル選択の確定と中止

```{test_view} ファイル選択の確定と中止
:id: TV_PICK
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

保存先の参照で別の名前を決定した場合とキャンセルした場合について、出力先欄の値を確認する。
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

不正な式で生成を指示したとき、入力の保持と、拒否理由に対応する通知を確認する。
```

**観点表**　{{ TV_REJECT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
```

項目 No. から詳細を開ける。実行環境と判定は {doc}`../results` に記載する。
