# E1　式の入力と出力先の選択（外部テスト仕様）

```{external_spec} 式の入力と出力先の選択
:id: TS_INPUT
:layout: focus
:targets: REQ_INPUT

電卓画面を対象に、次の観点ごとにテスト項目を定めます。
```

## 式の編集

```{test_view} 式の編集
:id: TV_KEYS
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

空の画面からキーを順に押します。編集だけではスタブを起動しません。
```

**観点表**　{{ TV_KEYS }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_KEYS)
:sort: case_no
:columns: case_no as "No.";keys as "キー操作"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_KEYS)
:sort: case_no
:columns: case_no as "No.";keys as "キー操作";input_note as "補足";exp_display as "式表示";exp_path as "出力先";exp_message as "生成操作の応答";exp_starts as "起動数"
```

## ファイル選択の確定と中止

```{test_view} ファイル選択の確定と中止
:id: TV_PICK
:layout: focus
:in_spec: TS_INPUT
:viewpoint: state
:technique: state_transition

8+2 を入力して参照を押し、OS ダイアログから別名または空文字が返る状況を再現します。
```

**観点表**　{{ TV_PICK }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
:columns: case_no as "No.";selection as "参照結果"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
:columns: case_no as "No.";selection as "参照結果";input_note as "補足";exp_display as "式表示";exp_path as "出力先";exp_message as "生成操作の応答";exp_starts as "起動数"
```

## 入力不備の通知

```{test_view} 入力不備の通知
:id: TV_REJECT
:layout: focus
:in_spec: TS_INPUT
:viewpoint: fault_response
:technique: error_guessing

不正な式で生成を押し、入力の保持、エラーの種類と起動数を確認します。
```

**観点表**　{{ TV_REJECT }}

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
:columns: case_no as "No.";formula as "入力式"
```

**項目表**

```{needtable}
:class: review-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
:columns: case_no as "No.";formula as "入力式";input_note as "補足";exp_display as "式表示";exp_path as "出力先";exp_message as "生成操作の応答";exp_starts as "起動数"
```

項目 No. から詳細へ進めます。実行した環境と判定は {doc}`../results` に記載します。
