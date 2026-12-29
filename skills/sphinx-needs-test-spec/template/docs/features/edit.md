# E1　式の編集（外部テスト）

```{external_spec} 式の編集
:id: TS_EDIT
:targets: REQ_EDIT
```

## 1字削除

```{test_view} 1字削除
:id: TV_BACK
:in_spec: TS_EDIT
:purpose: 式の末尾から1文字ずつ消えることを確認する。
:points: 削除前の表示=空|1文字|複数文字; 削除回数=1回|2回
:reason: 削除前の3状態を選ぶ。2回目も末尾の1文字だけが消えることを判別できるように、2回後も「8」が残る式を使う。

表示が空・1文字・複数文字のときに1字削除を押し、画面の表示を確認する。
```

## 関連文書

- {doc}`要求仕様書 <../requirements>`
- {doc}`仕様書 <../spec>`
- {doc}`テスト仕様書 <../index>`
