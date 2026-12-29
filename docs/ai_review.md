# AI による指摘候補

::::{dropdown} AI 指摘候補の概要と採用対応一覧を開く（8件・すべて採用対応済み）

要求・仕様・テスト項目・実装の記述を Claude（claude-opus-5-6）が 2026-12-28 に読み比べ、食い違いの候補を挙げた。2026-12-29 に8件すべてを採用した。{doc}`coverage` は、この表の採否とは独立に、更新した仕様・項目・実行結果から判定する。

:::{dropdown} AI 指摘候補と採用対応の詳細一覧（8件）

「」内は原文の引用である。引用元が変わって一致しなくなった候補は、回帰テストで検出する。

```{table}
:class: coverage-table ai-list

| 対象 | 根拠（原文の引用） | 採用した対応と確認先 | 採否 |
|---|---|---|---|
| {need}`SP_ERROR_LOG <SP_ERROR_LOG>` | 仕様「失敗時はログの末尾に error と理由コードを記録する」、U3-05・U3-06「:exp_tail: 記録なし」 | ログを開けない場合と出力先との競合を記録の例外に明記。U3-05・U3-06 と E3-12 で確認する。 | 採用（対応済み） |
| {need}`SP_PRESERVE <SP_PRESERVE>` | 仕様「スタブの異常時は既存モデルのバイト列を保持する」、U3-04「:exp_error: SaveError」 | {need}`SP_SAVE_ERROR <SP_SAVE_ERROR>` を追加。置換失敗時の保持を U3-04、画面の SaveError 通知を含む動作を E3-11 で確認する。 | 採用（対応済み） |
| {need}`REQ_RUN <REQ_RUN>` | 要求「出力先とログは別ファイルとし」、U3-06「:fault: 出力とログが同一」 | {need}`SP_CONFLICT <SP_CONFLICT>` を追加。同一ファイルの拒否と既存データの保護を U3-06・E3-12 で確認する。 | 採用（対応済み） |
| {need}`REQ_RUN <REQ_RUN>` | 要求「標準の応答期限は10秒」、E3-06「期限0.2秒」 | {need}`SP_DEADLINE <SP_DEADLINE>` を追加。E4-01・E4-02 で実際に渡す標準期限を検査する。短縮時の挙動は E3-06 で確認する。 | 採用（対応済み） |
| {need}`SP_TIMEOUT <SP_TIMEOUT>` | 仕様「応答期限を超えたスタブを強制終了して回収する」、E3-06「:exp_message: Timeout」 | 期限超過時の Timeout 表示を明記し、E3-06 で確認する。 | 採用（対応済み） |
| {need}`SP_BUSY <SP_BUSY>` | 仕様「処理中は生成ボタンを無効にして重複起動を防ぐ」、main.py「for button in self.buttons.values():」 | 全ボタンと出力先欄まで操作制限の範囲を広げ、E4-01・E4-02 で確認する。 | 採用（対応済み） |
| {need}`IMP_GUI <IMP_GUI>` | main.py「生成処理の終了を待っています。」 | {need}`SP_WAIT_CLOSE <SP_WAIT_CLOSE>` を追加。終了を保留し、待機通知後に処理を完了して閉じることを E4-02 で確認する。 | 採用（対応済み） |
| {need}`IMP_INI <IMP_INI>` | 実装の説明「相対パスは INI のあるフォルダを基準に解決する。」 | {need}`SP_INI <SP_INI>` を追加。作業フォルダと INI の場所を分け、モデルとログの保存先を E4-01・E4-02 で確認する。 | 採用（対応済み） |
```

:::

::::
