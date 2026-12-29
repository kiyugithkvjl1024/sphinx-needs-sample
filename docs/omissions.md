# 省略・対象外の記録

::::{dropdown} 本書の概要と承認ルールを開く（全8件・すべて承認済み）

理由つきの組み合わせ省略（5件）と、実行対象に含めない範囲（3件）の計8件を記録する。いずれも合格には数えない。全8件とも 2026-12-29 時点で承認済みである。

:::{dropdown} 記録・承認の運用ルール

`approval` が「未承認」の間、{doc}`coverage` の判定は「条件付き可」にとどまる。公開版には実名を記載せず、承認状態と日付を記録する。

:::

::::

## 組み合わせの省略

::::{dropdown} 組み合わせの省略一覧を開く（5件・すべて承認済み）

:::{dropdown} WV_DELETE｜空・1文字からの1字削除2回（2通り）［承認済み 2026-12-29］

```{waiver} 空・1文字からの1字削除2回（2通り）
:id: WV_DELETE
:waives: TV_DELETE
:template: waiver
:layout: record
:reason: [[omission_reason()]]
:risk: 空の表示を続けて削除したときだけ現れる不具合は検出できない。
:alternative: 空からの1回は E1-15、1文字からの1回は E1-16、複数文字からの2回は E1-17 で確認する。
:review_when: 削除の処理を、末尾の1文字を取り除く以外の方式に変えたとき。
:approval: 承認済み 2026-12-29
```

:::

:::{dropdown} WV_CLEAR｜空・1文字からのクリア2回（2通り）［承認済み 2026-12-29］

```{waiver} 空・1文字からのクリア2回（2通り）
:id: WV_CLEAR
:waives: TV_CLEAR
:template: waiver
:layout: record
:reason: [[omission_reason()]]
:risk: 空の表示を続けてクリアしたときだけ現れる不具合は検出できない。
:alternative: 空からの1回は E1-18、1文字からの1回は E1-19、複数文字からの2回は E1-20 で確認する。
:review_when: クリアの処理が操作前の表示や回数に依存するようになったとき。
:approval: 承認済み 2026-12-29
```

:::

:::{dropdown} WV_RIGHT_ONE｜加算・減算・乗算での右辺1（3通り）［承認済み 2026-12-29］

```{waiver} 加算・減算・乗算での右辺1（3通り）
:id: WV_RIGHT_ONE
:waives: TV_MODEL
:template: waiver
:layout: record
:reason: [[omission_reason()]]
:risk: 加算・減算・乗算で、右辺が1のときだけブロックを誤る不具合は検出できない。
:alternative: 3演算のブロックは E2-01・E2-02・E2-03、定数に1を置くことは E2-05 で確認する。
:review_when: 演算ブロックの種類を、演算子以外の値も使って決めるようにしたとき。
:approval: 承認済み 2026-12-29
```

:::

:::{dropdown} WV_LOG_ONLY｜既存ログだけがある状態での生成（1通り）［承認済み 2026-12-29］

```{waiver} 既存ログだけがある状態での生成（1通り）
:id: WV_LOG_ONLY
:waives: TV_SAVE
:template: waiver
:layout: record
:reason: [[omission_reason()]]
:risk: ログだけが残っている状態でのみ起こる追記の不具合は検出できない。
:alternative: ログの追記は E3-02、モデルの新規作成は E3-01 で確認する。
:review_when: ログの開き方を、既存モデルの有無で変えるようにしたとき。
:approval: 承認済み 2026-12-29
```

:::

:::{dropdown} WV_TIMEOUT_NEW｜既存モデルがない状態での応答停止（1通り）［承認済み 2026-12-29］

```{waiver} 既存モデルがない状態での応答停止（1通り）
:id: WV_TIMEOUT_NEW
:waives: TV_STOP
:template: waiver
:layout: record
:reason: [[omission_reason()]]
:risk: 応答期限を超えたときに、本来は作らないモデルを新しく作る不具合は検出できない。
:alternative: 異常応答でモデルを作らないことは E3-04、応答停止で既存モデルを保持することは E3-06 で確認する。
:review_when: 応答期限を超えた後の処理に、ファイルの作成を加えたとき。
:approval: 承認済み 2026-12-29
```

:::

::::

## 実行の対象外

::::{dropdown} 実行の対象外一覧を開く（3件・すべて承認済み）

:::{dropdown} WV_WINDOWS｜Windows 起動ランチャーの実行［承認済み 2026-12-29］

```{waiver} Windows 起動ランチャーの実行
:id: WV_WINDOWS
:waives: IMP_BAT
:template: waiver
:layout: record
:reason: テストの実行環境が Linux であり、Windows バッチを起動できない。
:risk: Python の検出や引数の受け渡しに失敗し、画面が開かない不具合は検出できない。
:alternative: バッチから開く画面は、外部テストの39項目で直接操作して確認する。バッチ自体の代替確認はない。
:review_when: Windows の実行環境を用意したとき、または run.bat を変えたとき。
:approval: 承認済み 2026-12-29
```

:::

:::{dropdown} WV_DIALOG｜OS のファイル選択ダイアログの操作［承認済み 2026-12-29］

```{waiver} OS のファイル選択ダイアログの操作
:id: WV_DIALOG
:waives: SP_PICK, SP_CANCEL
:template: waiver
:layout: record
:reason: OS が描画するダイアログを自動テストから操作できないため、戻り値を差し替えて実行する。
:risk: ダイアログの表示、初期フォルダ、拡張子の補完の不具合は検出できない。
:alternative: 確定と取消の戻り値を渡し、出力先欄の値を E1-05・E1-06 で確認する。
:review_when: ダイアログの呼び出し方を変えたとき、または手動で確認する機会を設けたとき。
:approval: 承認済み 2026-12-29
```

:::

:::{dropdown} WV_MATLAB｜実 MATLAB・Simulink との接続［承認済み 2026-12-29］

```{waiver} 実 MATLAB・Simulink との接続
:id: WV_MATLAB
:waives: IMP_STUB
:template: waiver
:layout: record
:reason: このツールは MATLAB なしで動くスタブだけを使い、実機へ切り替える機能を持たない。
:risk: 実 MATLAB の起動・終了と、Simulink で開けるモデルになることは確認できない。
:alternative: スタブが返すブロックと接続は U2-01〜U2-04、保存した JSON は E2-01〜E2-05 で確認する。
:review_when: engine._run_stub を実 MATLAB との連携に差し替えたとき。
:approval: 承認済み 2026-12-29
```

:::

::::
