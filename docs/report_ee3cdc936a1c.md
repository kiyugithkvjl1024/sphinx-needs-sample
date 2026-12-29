---
orphan: true
---

# テスト報告書（ベーステスト仕様書 Ver: ee3cdc936a1c）

(report-ee3cdc936a1c-cover)=
## 表紙シート

過去版の記録である。表と実行結果は記録時点の値であり、別文書へのリンクは現行版を指す。

::::{dropdown} 表紙シートを開く（土台のテスト仕様書 Ver・テスト対象 Ver・テスト方針・テスト範囲・結果サマリ）

<!-- record_results:cover-start -->

| 項目 | 内容 |
|---|---|
| 文書名 | 四則演算モデル生成ツールのテスト報告書（ベーステスト仕様書 Ver: `ee3cdc936a1c`） |
| 版区分 | 過去版（版別一覧・過去版アーカイブは {doc}`report` を参照） |
| 上位文書（テスト仕様書） | {doc}`index`（単体テスト仕様 U1〜U3・外部テスト仕様 E1〜E4・テスト項目一覧 {doc}`items`） |
| 土台のテスト仕様書 Ver | `ee3cdc936a1c`（仕様原稿・テストコードから算出する `spec_rev`） |
| テスト対象 Ver | `67c323a906d9`（ツール一式から算出する `tool_ver`） |
| 実行回（UTC） | `20261229T023927.153776Z` |
| 実行環境 | `Linux-Python3.11.15-Tk-MATLAB-stub` |
| 結果サマリ | **合格 57件** / **不合格 0件** / **実行エラー 0件** / **未実施 0件**（単体 18件・外部 39件） |

<!-- record_results:cover-end -->

:::{dropdown} テスト方針

- 要求仕様書（{doc}`requirements`）・仕様書（{doc}`spec`）・設計書（{doc}`design`）・実装対応表（{doc}`implementation`）に対応づけたテスト仕様書（{doc}`index`・ベース Ver: `ee3cdc936a1c`）を上位文書とし、単体テスト（U1〜U3）と外部テスト（E1〜E4）の実行結果を記録・報告する。
- 単体テストでは境界値分析・同値分割・エラー推測により、式の解析関数・モデル構築関数・生成エンジンの異常応答を関数単位で切り分けて検証する。
- 外部テストでは Tk の GUI 画面を起動してボタンと入力欄を操作し、別プロセスの Python 製 MATLAB スタブを通じて保存 JSON・画面プレビュー・子プロセス回収・ログ順序を検証する。
- テスト仕様書そのものには実行結果を記載せず、テスト仕様書のベース版ごとに1冊ずつ作成する本書（テスト報告書）の項目表に「結果」「対象外の理由」「テスト対象の版（Ver）」の3列を加えて記録する。

:::

:::{dropdown} テスト範囲

- **実施対象（全57件）**:
  - 単体テスト（18件）: U1 式の解析（8件）、U2 ブロックの構築（4件）、U3 生成処理の異常応答（6件）
  - 外部テスト（39件）: E1 式の入力と出力先の選択（20件）、E2 四則演算モデルの生成（5件）、E3 起動・終了とファイル出力（12件）、E4 起動設定と生成中の操作（2件）
- **対象外・省略範囲（全8件・すべて承認済み）**:
  - 実行対象外（3件）: Windows 起動ランチャー `run.bat` の実行（`WV_WINDOWS`）、OS ネイティブのファイル選択ダイアログ描画操作（戻り値差し替えで代替、`WV_DIALOG`）、実 MATLAB・Simulink との接続（`WV_MATLAB`）
  - 理由付き組み合わせ省略（5件・9通り）: `WV_DELETE`、`WV_CLEAR`、`WV_RIGHT_ONE`、`WV_LOG_ONLY`、`WV_TIMEOUT_NEW`
  - 各項目のリスク・代替確認・見直し条件は {doc}`omissions` に記載する。

:::

:::{dropdown} 実行前提と版情報の算出方法

外部テストは Tk の画面を起動し、ボタンと入力欄を操作する。ファイル選択では OS のダイアログの戻り値を指定する。モデル生成には別プロセスの Python 製 MATLAB スタブを使う。実際の MATLAB、Simulink、Windows バッチは今回の実行対象外である。

`python tests/record_results.py` が実行した unittest の結果である。テスト対象 Ver（`tool_ver`）はツール一式、土台のテスト仕様書 Ver（`spec_rev`）は仕様原稿とテストコードの内容から算出する。

:::

:::{dropdown} 関連文書（別文書）

| 役割 | 文書 | 内容 |
|---|---|---|
| テスト報告書一覧 | {doc}`report` | ベーステスト仕様書 Ver ごとのテスト報告書一覧・過去版アーカイブ |
| テスト仕様書（上位文書） | {doc}`index` | 本報告書の土台となる機能別テスト仕様とテスト項目一覧（{doc}`items`） |
| 要求仕様書 | {doc}`requirements` | システム全体の要求定義（`REQ_*`） |
| 仕様書 | {doc}`spec` | 合否判定可能な振る舞いの仕様定義（`SP_*`） |
| 設計書 | {doc}`design` | モジュール設計と単体テスト方針（`DS_*`） |
| 実装対応表 | {doc}`implementation` | 設計とソースコード・設定ファイルの対応一覧（`IMP_*`） |
| 確認・監査用の参照文書 | {doc}`coverage` | トレーサビリティと網羅性の判定、省略・対象外の記録（{doc}`omissions`）、各種調査資料 |

:::

::::

(report-ee3cdc936a1c-common-settings)=
## 共通設定と期待値の表記

::::{dropdown} 共通設定と期待値の表記を開く

項目表で明記しない条件および「—」のセルは共通設定に従う。テスト仕様書の {ref}`common-settings` および {ref}`expected-notation` と同一の前提を適用する。

:::{dropdown} 共通設定の一覧表

| 項目 | 共通値 | 備考 |
|---|---|---|
| 入力式 | 8+2 | 左辺 8、演算 加算、右辺 2 |
| 出力先 | 一時フォルダ内の `model.json` | 書き込み可能な絶対パス |
| 既存モデル | なし | 「あり」の項目では置換・保持を判別できるファイルを用意する |
| 既存ログ | なし | 「あり」の項目では追記を判別できるファイルを用意する |
| 生成操作 | 1回 | 編集・ファイル選択のみの節では実行しない |
| 応答期限 | 10秒 | タイムアウト試験の短縮値は項目表の前に対象の No. とともに記載する |

:::

:::{dropdown} 期待値の表記一覧表

| 表記 | 内容 |
|---|---|
| 規定の3本 | 定数 A → OP 第1端子、定数 B → OP 第2端子、OP → 出力 Y |
| 規定位置 | A `(40,40)`、B `(40,140)`、OP `(200,90)`、Y `(360,90)` |
| ログ: 正常 | `start → generated → close → saved` |
| ログ: 追記・正常 | 既存ログの末尾に正常順序を追記 |
| ログ: 異常 | `start → close → error` |
| ログ: 入力拒否 | `error` のみ |
| ログ: 保存失敗 | `start → generated → close → error` の順で末尾に `SaveError` を記録 |
| ログ: 記録なし | ログを開けない場合、またはモデルと同じファイルの場合は追記しない |
| 回収済み | 子プロセスが終了し、親が終了状態を取得済み |

:::

::::

## 単体テスト報告

### U1　式の解析

:::::{dropdown} U1　式の解析の報告を開く（UT_PARSE｜8件）

上位テスト仕様: `UT_PARSE`（{doc}`features/parse`）。

::::{dropdown} 整数の範囲と桁数（TV_LIMIT｜4件）

観点定義: `TV_LIMIT`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | U1-01 | U1-02 | U1-04 | U1-05 | 補足 |
| --- | --- | --- | --- | --- | --- | --- |
| 整数の境界 | 最小 | ○ |  |  |  |  |
| 整数の境界 | 最大 |  | ○ |  |  |  |
| 桁超過 | 左辺 |  |  | ○ |  |  |
| 桁超過 | 右辺 |  |  |  | ○ |  |
| 先頭ゼロ | 桁数に算入 |  |  |  | ○ |  |

**選定理由**　左右の桁制限を独立に確かめるため、片側だけが5桁の式を2通り選ぶ。右辺の「00002」は、先頭ゼロを桁数に含めているかを判別できる。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

| No. | 入力式 | 戻り値／例外 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| U1-01 | 0+0 | (0, +, 0) | 合格 | — | 67c323a906d9 |
| U1-02 | 9999-9999 | (9999, -, 9999) | 合格 | — | 67c323a906d9 |
| U1-04 | 10000+2 | InvalidExpression | 合格 | — | 67c323a906d9 |
| U1-05 | 8+00002 | InvalidExpression | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 先頭ゼロと数値変換（TV_ZERO｜2件）

観点定義: `TV_ZERO`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | U1-03 | U1-06 | 補足 |
| --- | --- | --- | --- | --- |
| 先頭ゼロ | 非ゼロの値 | ○ |  |  |
| 先頭ゼロ | 除数ゼロ |  | ○ | 十進整数変換後に0を判定する。 |

**選定理由**　先頭ゼロ付きの文字列を十進整数へ変換してから除算可否を判定する仕様に合わせ、非ゼロ値と除数ゼロの2通りを選ぶ。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

| No. | 入力式 | 戻り値／例外 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| U1-03 | 0008/02 | (8, /, 2) | 合格 | — | 67c323a906d9 |
| U1-06 | 8/00 | DivisionByZero | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 構文違反（TV_SYNTAX｜2件）

観点定義: `TV_SYNTAX`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | U1-07 | U1-08 | 補足 |
| --- | --- | --- | --- | --- |
| 構文違反 | 小数 | ○ |  |  |
| 構文違反 | 演算子複数 |  | ○ |  |

**選定理由**　数値の書式違反には「小数」（1.5+2）、式全体の構造違反には「演算子複数」（8+2-1）を選ぶ。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

| No. | 入力式 | 戻り値／例外 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| U1-07 | 1.5+2 | InvalidExpression | 合格 | — | 67c323a906d9 |
| U1-08 | 8+2-1 | InvalidExpression | 合格 | — | 67c323a906d9 |

:::

::::

:::::

### U2　ブロックの構築

:::::{dropdown} U2　ブロックの構築の報告を開く（UT_MODEL｜4件）

上位テスト仕様: `UT_MODEL`（{doc}`features/blocks`）。

::::{dropdown} 演算子と端子順（TV_BLOCK｜4件）

観点定義: `TV_BLOCK`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | U2-01 | U2-02 | U2-03 | U2-04 | 補足 |
| --- | --- | --- | --- | --- | --- | --- |
| 演算 | 加算 | ○ |  |  |  |  |
| 演算 | 減算 |  | ○ |  |  | 左辺を第1端子へ接続する。逆順では符号が反転する。 |
| 演算 | 乗算 |  |  | ○ |  |  |
| 演算 | 除算 |  |  |  | ○ |  |

**選定理由**　左右に異なる値（8と2）を与え、減算・除算での入力端子逆転を検出できるようにする。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の期待値**　定数ブロック A・B の値　A＝8、B＝2 ／ ブロック間の接続　規定の3本（定数A→OP第1端子、定数B→OP第2端子、OP→出力Y） ／ ブロックの配置座標　規定位置（A (40,40)、B (40,140)、OP (200,90)、Y (360,90)）

| No. | 演算 | 演算ブロック | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| U2-01 | 加算 | Add | 合格 | — | 67c323a906d9 |
| U2-02 | 減算 | Subtract | 合格 | — | 67c323a906d9 |
| U2-03 | 乗算 | Multiply | 合格 | — | 67c323a906d9 |
| U2-04 | 除算 | Divide | 合格 | — | 67c323a906d9 |

:::

::::

:::::

### U3　生成処理の異常応答

:::::{dropdown} U3　生成処理の異常応答の報告を開く（UT_RUN｜6件）

上位テスト仕様: `UT_RUN`（{doc}`features/engine`）。

::::{dropdown} スタブの終了と応答（TV_RESPONSE｜3件）

観点定義: `TV_RESPONSE`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | U3-01 | U3-02 | U3-03 | 補足 |
| --- | --- | --- | --- | --- | --- |
| プロセス | 終了失敗 | ○ |  |  |  |
| 応答の妥当性 | 構文不正 |  | ○ |  |  |
| 応答の妥当性 | 構造不正 |  |  | ○ |  |

**選定理由**　終了コードが正常でも応答が正しいとは限らない。異常終了に加え、JSON として読めない場合と、読めてもブロックが欠ける場合を選ぶ。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　事前条件　実行前に既存モデルファイルを配置

**共通の期待値**　出力先モデルファイル　既存モデルのバイト列を変更せず保持 ／ ログの末尾イベント　末尾に error と理由コードを記録

| No. | 障害 | 例外 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| U3-01 | 異常終了 | StubError | 合格 | — | 67c323a906d9 |
| U3-02 | 不正JSON | StubError | 合格 | — | 67c323a906d9 |
| U3-03 | ブロック欠落 | StubError | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} モデル保存とログ出力（TV_STORAGE｜3件）

観点定義: `TV_STORAGE`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | U3-04 | U3-05 | U3-06 | 補足 |
| --- | --- | --- | --- | --- | --- |
| 保存 | 置換不可 | ○ |  |  | 一時ファイルからの置換のみを失敗させる。 |
| ログ先 | 種別不正 |  | ○ |  |  |
| ログ先 | モデルと競合 |  |  | ○ |  |

**選定理由**　置換時に起きる障害と、ログ先の種別・出力先との競合による障害は、発生段階に応じて例外とログが異なるため3件を分けて選ぶ。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　事前条件　実行前に既存モデルファイルを配置

**共通の期待値**　出力先モデルファイル　既存モデルのバイト列を変更せず保持

| No. | 障害 | 例外 | ログ末尾 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- | --- |
| U3-04 | 置換拒否 | SaveError | error | 合格 | — | 67c323a906d9 |
| U3-05 | ログ先がディレクトリ | LogError | 記録なし | 合格 | — | 67c323a906d9 |
| U3-06 | 出力とログが同一 | InvalidPath | 記録なし | 合格 | — | 67c323a906d9 |

:::

::::

:::::

## 外部テスト報告

### E1　式の入力と出力先の選択

:::::{dropdown} E1　式の入力と出力先の選択の報告を開く（TS_INPUT｜20件）

上位テスト仕様: `TS_INPUT`（{doc}`features/input`）。

::::{dropdown} 数字入力（TV_DIGIT｜3件）

観点定義: `TV_DIGIT`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E1-01 | E1-10 | E1-11 | 補足 |
| --- | --- | --- | --- | --- | --- |
| 数字入力 | 1回 |  | ○ |  |  |
| 数字入力 | 異なる数字を連続 | ○ |  |  |  |
| 数字入力 | 同じ数字を連続 |  |  | ○ | 先頭のゼロも表示に残す。 |

**選定理由**　全数字を順に押す項目に加え、同じキーの連続入力が1回にまとまる不具合を検出するために 00 を選ぶ。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　生成操作　実行しない（編集・ファイル選択のみ）

**共通の期待値**　出力先パス欄　既定の出力先（共通設定の model.json）を維持 ／ スタブの起動回数　0回（起動しない）

| No. | 操作列 | 式表示 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| E1-01 | 1234567890 | 1234567890 | 合格 | — | 67c323a906d9 |
| E1-10 | 8 | 8 | 合格 | — | 67c323a906d9 |
| E1-11 | 00 | 00 | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 演算キー（TV_OPERATOR｜4件）

観点定義: `TV_OPERATOR`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E1-02 | E1-12 | E1-13 | E1-14 | 補足 |
| --- | --- | --- | --- | --- | --- | --- |
| 演算キー | + | ○ |  |  |  |  |
| 演算キー | - |  | ○ |  |  |  |
| 演算キー | * |  |  | ○ |  | 画面上の × キーに対応する。 |
| 演算キー | ÷ |  |  |  | ○ | 画面上の ÷ キーに対応する。表示記号は / である。 |

**選定理由**　キーと演算子の対応を1つずつ確認できるように、左辺を8にそろえて4種類を比較する。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　生成操作　実行しない（編集・ファイル選択のみ） ／ キー表記　画面の × キーは *、÷ キーは / で表記

**共通の期待値**　出力先パス欄　既定の出力先（共通設定の model.json）を維持 ／ スタブの起動回数　0回（起動しない）

| No. | 操作列 | 式表示 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| E1-02 | 8+ | 8+ | 合格 | — | 67c323a906d9 |
| E1-12 | 8- | 8- | 合格 | — | 67c323a906d9 |
| E1-13 | 8* | 8* | 合格 | — | 67c323a906d9 |
| E1-14 | 8/ | 8/ | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 1字削除（TV_DELETE｜4件）

観点定義: `TV_DELETE`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E1-03 | E1-15 | E1-16 | E1-17 | 補足 |
| --- | --- | --- | --- | --- | --- | --- |
| 削除前の表示 | 空 |  | ○ |  |  |  |
| 削除前の表示 | 1文字 |  |  | ○ |  |  |
| 削除前の表示 | 複数文字 | ○ |  |  | ○ |  |
| 削除回数 | 1回 | ○ | ○ | ○ |  |  |
| 削除回数 | 2回 |  |  |  | ○ | 空・1文字からの2回操作を省略。初回で空になり、2回目は空からの1回と同じになる。 |

**選定理由**　削除前の表示は空・1文字・複数文字の3状態を選ぶ。連続削除では、2回目も末尾の1文字だけが消えるかを判別できるよう、2回後も「8」が残る「8+2」を使う。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　生成操作　実行しない（編集・ファイル選択のみ） ／ キー表記　⌫ は1字削除キー

**共通の期待値**　出力先パス欄　既定の出力先（共通設定の model.json）を維持 ／ スタブの起動回数　0回（起動しない）

| No. | 操作列 | 式表示 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| E1-03 | 8+2⌫ | 8+ | 合格 | — | 67c323a906d9 |
| E1-15 | ⌫ | 空 | 合格 | — | 67c323a906d9 |
| E1-16 | 0⌫ | 空 | 合格 | — | 67c323a906d9 |
| E1-17 | 8+2⌫⌫ | 8 | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 全消去（TV_CLEAR｜4件）

観点定義: `TV_CLEAR`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E1-04 | E1-18 | E1-19 | E1-20 | 補足 |
| --- | --- | --- | --- | --- | --- | --- |
| クリア前の表示 | 空 |  | ○ |  |  |  |
| クリア前の表示 | 1文字 |  |  | ○ |  |  |
| クリア前の表示 | 複数文字 | ○ |  |  | ○ |  |
| クリア回数 | 1回 | ○ | ○ | ○ |  |  |
| クリア回数 | 2回 |  |  |  | ○ | 空・1文字からの2回操作を省略。初回で空になり、2回目は空からの1回と同じになる。 |

**選定理由**　複数文字では1回で全消去でき、連続操作でも空表示を保てることを確かめるため、操作前の3状態に複数文字の2回操作を加える。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　生成操作　実行しない（編集・ファイル選択のみ） ／ キー表記　C はクリアキー

**共通の期待値**　出力先パス欄　既定の出力先（共通設定の model.json）を維持 ／ スタブの起動回数　0回（起動しない）

| No. | 操作列 | 式表示 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| E1-04 | 8+2C | 空 | 合格 | — | 67c323a906d9 |
| E1-18 | C | 空 | 合格 | — | 67c323a906d9 |
| E1-19 | 0C | 空 | 合格 | — | 67c323a906d9 |
| E1-20 | 8+2CC | 空 | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} ファイル選択の確定と中止（TV_PICK｜2件）

観点定義: `TV_PICK`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E1-05 | E1-06 | 補足 |
| --- | --- | --- | --- | --- |
| 選択の終了方法 | 確定 | ○ |  |  |
| 選択の終了方法 | 取消 |  | ○ | ダイアログが空文字を返すケース。 |

**選定理由**　キャンセル時の意図しない上書きを検出するため、元の保存先を設定した状態で確定と取消を比較する。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　生成操作　実行しない（編集・ファイル選択のみ）

**共通の期待値**　画面の式表示　「8+2」を表示 ／ スタブの起動回数　0回（起動しない）

| No. | 参照結果 | 出力先 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| E1-05 | 別名を選択 | 別名 | 合格 | — | 67c323a906d9 |
| E1-06 | キャンセル | 既定 | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 入力不備の通知（TV_REJECT｜3件）

観点定義: `TV_REJECT`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E1-07 | E1-08 | E1-09 | 補足 |
| --- | --- | --- | --- | --- | --- |
| 式の構造 | 右辺欠落 | ○ |  |  |  |
| 整数の範囲 | 上限超過 |  | ○ |  |  |
| 除数 | ゼロ |  |  | ○ | 構文は正しいが除算不可となる境界値。 |

**選定理由**　細かな書式境界は単体テスト（U1）に委ね、画面では拒否理由の異なる代表例3件に絞る。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の期待値**　出力先パス欄　既定の出力先（共通設定の model.json）を維持 ／ 生成時の画面通知　E1-07・E1-08 は InvalidExpression（式の書式・桁数エラー）を表示、E1-09 は DivisionByZero（ゼロ除算エラー）を表示 ／ スタブの起動回数　0回（起動しない）

| No. | 入力式 | 式表示 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| E1-07 | 8+ | 8+ | 合格 | — | 67c323a906d9 |
| E1-08 | 10000+2 | 10000+2 | 合格 | — | 67c323a906d9 |
| E1-09 | 8/0 | 8/0 | 合格 | — | 67c323a906d9 |

:::

::::

:::::

### E2　四則演算モデルの生成

:::::{dropdown} E2　四則演算モデルの生成の報告を開く（TS_MODEL｜5件）

上位テスト仕様: `TS_MODEL`（{doc}`features/model`）。

::::{dropdown} 演算の種類と除数の境界（TV_MODEL｜5件）

観点定義: `TV_MODEL`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E2-01 | E2-02 | E2-03 | E2-04 | E2-05 | 補足 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 演算 | 加算 | ○ |  |  |  |  | 右辺「1」を省略。除算以外は右辺2でブロック種別を判別できる。 |
| 演算 | 減算 |  | ○ |  |  |  | 右辺「1」を省略。除算以外は右辺2でブロック種別を判別できる。 |
| 演算 | 乗算 |  |  | ○ |  |  | 右辺「1」を省略。除算以外は右辺2でブロック種別を判別できる。 |
| 演算 | 除算 |  |  |  | ○ | ○ |  |
| 右辺 | 2 | ○ | ○ | ○ | ○ |  |  |
| 右辺 | 1 |  |  |  |  | ○ | 除数0は入力不備の通知（TV_REJECT）で確認する。 |

**選定理由**　4演算の比較は右辺2にそろえる。除算のみゼロ除算との成功境界として右辺1を追加する。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の期待値**　ブロック間の接続　規定の3本（定数A→OP第1端子、定数B→OP第2端子、OP→出力Y） ／ ブロックの配置座標　規定位置（A (40,40)、B (40,140)、OP (200,90)、Y (360,90)） ／ プレビュー画面の演算ブロック表示　保存した演算ブロック（OP）名と一致

| No. | 演算 | 右辺 | 演算ブロック | 定数 A・B | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E2-01 | 加算 | 2 | Add | 8・2 | 合格 | — | 67c323a906d9 |
| E2-02 | 減算 | 2 | Subtract | 8・2 | 合格 | — | 67c323a906d9 |
| E2-03 | 乗算 | 2 | Multiply | 8・2 | 合格 | — | 67c323a906d9 |
| E2-04 | 除算 | 2 | Divide | 8・2 | 合格 | — | 67c323a906d9 |
| E2-05 | 除算 | 1 | Divide | 8・1 | 合格 | — | 67c323a906d9 |

:::

::::

:::::

### E3　起動・終了とファイル出力

:::::{dropdown} E3　起動・終了とファイル出力の報告を開く（TS_RUN｜12件）

上位テスト仕様: `TS_RUN`（{doc}`features/run`）。

::::{dropdown} 初回生成と上書き（TV_SAVE｜3件）

観点定義: `TV_SAVE`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E3-01 | E3-02 | E3-03 | 補足 |
| --- | --- | --- | --- | --- | --- |
| 既存モデル | なし | ○ |  |  | 既存ログ「あり」を省略。ログ追記は既存モデルの有無で分岐しない。既存モデルありの項目で全置換と追記の違いを確認する。 |
| 既存モデル | あり |  | ○ | ○ | モデルは全置換、ログは追記。 |
| 既存ログ | なし | ○ |  | ○ |  |
| 既存ログ | あり |  | ○ |  |  |

**選定理由**　モデルの全置換とログの追記は更新方式が異なるため、既存モデルと既存ログの有無を組み合わせた3通りを選ぶ。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の期待値**　生成時の画面通知　「生成完了」を表示 ／ スタブの起動回数　1回（別プロセスで1回起動） ／ スタブ子プロセスの終了確認　終了後に親プロセスが終了状態を回収済み

| No. | 既存モデル | 既存ログ | モデル | ログ順序 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E3-01 | なし | なし | 新規 | 正常 | 合格 | — | 67c323a906d9 |
| E3-02 | あり | あり | 全置換 | 追記・正常 | 合格 | — | 67c323a906d9 |
| E3-03 | あり | なし | 全置換 | 正常 | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 異常応答とタイムアウト（TV_STOP｜3件）

観点定義: `TV_STOP`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E3-04 | E3-05 | E3-06 | 補足 |
| --- | --- | --- | --- | --- | --- |
| スタブ応答 | ブロック欠落 | ○ | ○ |  |  |
| スタブ応答 | 応答停止 |  |  | ○ | 既存モデル「なし」を省略。応答期限の判定と強制終了は既存モデルの有無に依存しない。既存モデルありでプロセスの終了と既存モデルの保護を同時に確認する。 |
| 既存モデル | なし | ○ |  |  |  |
| 既存モデル | あり |  | ○ | ○ | 失敗前後のバイト列を比較する。 |

**選定理由**　応答内容の不正と応答停止ではプロセスの終了手順が異なるため、双方の異常に既存モデルの有無を組み合わせた3通りを選ぶ。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　事前条件　E3-06 は 応答期限を0.2秒に短縮（標準は10秒）

**共通の期待値**　生成時の画面通知　E3-04・E3-05 は StubError（スタブ異常応答エラー）を表示、E3-06 は Timeout（応答期限超過エラー）を表示 ／ スタブの起動回数　1回（別プロセスで1回起動） ／ スタブ子プロセスの終了確認　終了後に親プロセスが終了状態を回収済み ／ ログの記録順序　異常（start → close → error の順で記録）

| No. | スタブ応答 | 既存モデル | モデル | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- | --- |
| E3-04 | ブロック欠落 | なし | 未作成 | 合格 | — | 67c323a906d9 |
| E3-05 | ブロック欠落 | あり | 保持 | 合格 | — | 67c323a906d9 |
| E3-06 | 応答停止 | あり | 保持 | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 保存先の受付条件（TV_PATH｜4件）

観点定義: `TV_PATH`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E3-07 | E3-08 | E3-09 | E3-10 | 補足 |
| --- | --- | --- | --- | --- | --- | --- |
| パス形式 | 相対 | ○ |  |  |  |  |
| パス形式 | 絶対 |  | ○ | ○ | ○ |  |
| 拡張子 | 小文字 | ○ |  | ○ |  |  |
| 拡張子 | 対象外 |  | ○ |  |  |  |
| 拡張子 | 大文字 |  |  |  | ○ | 小文字 .json と同等に受理する。 |
| 親フォルダ | あり | ○ | ○ |  | ○ |  |
| 親フォルダ | なし |  |  | ○ |  |  |

**選定理由**　拒否条件を項目ごとに1つずつ変え、大文字拡張子（.JSON）を有効な対照例とする。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の期待値**　生成時の画面通知　E3-07・E3-08・E3-09 は InvalidPath（出力先パス不正エラー）を表示、E3-10 は「生成完了」を表示 ／ スタブの起動回数　E3-07・E3-08・E3-09 は 0回（起動しない）、E3-10 は 1回（別プロセスで1回起動） ／ スタブ子プロセスの終了確認　E3-07・E3-08・E3-09 は 起動しないため回収対象なし、E3-10 は 終了後に親プロセスが終了状態を回収済み

| No. | 出力先 | モデル | ログ順序 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- | --- |
| E3-07 | 相対パス | 未作成 | 入力拒否 | 合格 | — | 67c323a906d9 |
| E3-08 | 拡張子.txt | 未作成 | 入力拒否 | 合格 | — | 67c323a906d9 |
| E3-09 | 親なし | 未作成 | 入力拒否 | 合格 | — | 67c323a906d9 |
| E3-10 | 拡張子.JSON | 新規 | 正常 | 合格 | — | 67c323a906d9 |

:::

::::

::::{dropdown} 保存の失敗とパスの競合（TV_WRITE｜2件）

観点定義: `TV_WRITE`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E3-11 | E3-12 | 補足 |
| --- | --- | --- | --- | --- |
| 障害 | 置換拒否 | ○ |  |  |
| 障害 | 出力とログが同一 |  | ○ |  |

**選定理由**　保存直前の失敗と起動前の拒否を選ぶ。どちらも元のモデルを守る必要があるが、ログに失敗を記録できるのは前者だけである。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　事前条件　実行前に既存モデルファイルを配置

**共通の期待値**　生成時の画面通知　E3-11 は SaveError（モデルの保存失敗）を表示、E3-12 は InvalidPath（出力先パス不正エラー）を表示 ／ スタブの起動回数　E3-11 は 1回（別プロセスで1回起動）、E3-12 は 0回（起動しない） ／ スタブ子プロセスの終了確認　E3-11 は 終了後に親プロセスが終了状態を回収済み、E3-12 は 起動しないため回収対象なし ／ 出力先モデルファイル　既存モデルのバイト列を変更せず保持

| No. | 障害 | ログ順序 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| E3-11 | 置換拒否 | 保存失敗 | 合格 | — | 67c323a906d9 |
| E3-12 | 出力とログが同一 | 記録なし | 合格 | — | 67c323a906d9 |

:::

::::

:::::

### E4　起動設定と生成中の操作

:::::{dropdown} E4　起動設定と生成中の操作の報告を開く（TS_SESSION｜2件）

上位テスト仕様: `TS_SESSION`（{doc}`features/session`）。

::::{dropdown} 起動設定と生成中の操作（TV_SESSION｜2件）

観点定義: `TV_SESSION`。

:::{dropdown} 観点表と選定理由（星取り表・補足列）

**観点表**

| 観点 | 値 | E4-01 | E4-02 | 補足 |
| --- | --- | --- | --- | --- |
| 生成中の操作 | 再生成 | ○ |  |  |
| 生成中の操作 | 閉じる |  | ○ |  |

**選定理由**　再生成は無視し、終了要求は処理完了まで保留する。この違いを同じ生成条件で比べる。パスの基準の取り違えを検出するため、INI を作業フォルダの外に置く。

:::

:::{dropdown} 項目表と実行結果（結果・対象外の理由・テスト対象の版）

**項目表**

**共通の条件**　作業フォルダとは別のフォルダに INI を置き、モデルとログを相対パスで指定

**共通の期待値**　モデルとログの保存先　INI のあるフォルダを基準に相対パスを解決 ／ スタブの標準応答期限　10秒 ／ 全ボタンと出力先パス欄　すべて無効 ／ スタブの起動回数　1回（別プロセスで1回起動） ／ 生成時の画面通知　E4-01 は「生成完了」を表示、E4-02 は 生成処理の終了を待っています。

| No. | 生成中の操作 | 処理後の画面 | 結果 | 対象外の理由 | テスト対象 Ver |
| --- | --- | --- | --- | --- | --- |
| E4-01 | 再生成 | 操作可能 | 合格 | — | 67c323a906d9 |
| E4-02 | 閉じる | 終了 | 合格 | — | 67c323a906d9 |

:::

::::

:::::

## 対象外・省略の報告

::::{dropdown} 対象外・省略の報告を開く（実行対象外 3件・組み合わせ省略 5件）

実行対象外とした範囲および理由付きで省略した組み合わせを報告する。いずれも合格には数えない。リスク・代替確認・見直し条件の詳細は {doc}`omissions` を参照する。

:::{dropdown} 対象外・省略の一覧表（全8件）

| ID | 対象外・省略項目 | 対象 | 理由 | 承認 |
| --- | --- | --- | --- | --- |
| WV_DELETE | 空・1文字からの1字削除2回（2通り） | TV_DELETE | 初回で空になり、2回目は空からの1回と同じになる。 | 承認済み 2026-12-29 |
| WV_CLEAR | 空・1文字からのクリア2回（2通り） | TV_CLEAR | 初回で空になり、2回目は空からの1回と同じになる。 | 承認済み 2026-12-29 |
| WV_RIGHT_ONE | 加算・減算・乗算での右辺1（3通り） | TV_MODEL | 除算以外は右辺2でブロック種別を判別できる。 | 承認済み 2026-12-29 |
| WV_LOG_ONLY | 既存ログだけがある状態での生成（1通り） | TV_SAVE | ログ追記は既存モデルの有無で分岐しない。既存モデルありの項目で全置換と追記の違いを確認する。 | 承認済み 2026-12-29 |
| WV_TIMEOUT_NEW | 既存モデルがない状態での応答停止（1通り） | TV_STOP | 応答期限の判定と強制終了は既存モデルの有無に依存しない。既存モデルありでプロセスの終了と既存モデルの保護を同時に確認する。 | 承認済み 2026-12-29 |
| WV_WINDOWS | Windows 起動ランチャーの実行 | IMP_BAT | テストの実行環境が Linux であり、Windows バッチを起動できない。 | 承認済み 2026-12-29 |
| WV_DIALOG | OS のファイル選択ダイアログの操作 | SP_PICK, SP_CANCEL | OS が描画するダイアログを自動テストから操作できないため、戻り値を差し替えて実行する。 | 承認済み 2026-12-29 |
| WV_MATLAB | 実 MATLAB・Simulink との接続 | IMP_STUB | このツールは MATLAB なしで動くスタブだけを使い、実機へ切り替える機能を持たない。 | 承認済み 2026-12-29 |

:::

::::

## 実行結果レコード

<!-- record_results:records-start -->

:::::{dropdown} 実行結果レコードを開く（全57件・単体18件／外部39件）

:::{dropdown} 実行結果レコードの一覧表（全57件）

| ID | 項目 | 判定 | テスト対象 Ver |
| --- | --- | --- | --- |
| UR_ALIAS | TC_ALIAS | passed | 67c323a906d9 |
| UR_BAD_JSON | TC_BAD_JSON | passed | 67c323a906d9 |
| UR_BAD_MODEL | TC_BAD_MODEL | passed | 67c323a906d9 |
| UR_BLOCK_ADD | TC_BLOCK_ADD | passed | 67c323a906d9 |
| UR_BLOCK_DIVIDE | TC_BLOCK_DIVIDE | passed | 67c323a906d9 |
| UR_BLOCK_MULTIPLY | TC_BLOCK_MULTIPLY | passed | 67c323a906d9 |
| UR_BLOCK_SUBTRACT | TC_BLOCK_SUBTRACT | passed | 67c323a906d9 |
| UR_DECIMAL | TC_DECIMAL | passed | 67c323a906d9 |
| UR_EXIT | TC_EXIT | passed | 67c323a906d9 |
| UR_EXTRA | TC_EXTRA | passed | 67c323a906d9 |
| UR_LOG_ERROR | TC_LOG_ERROR | passed | 67c323a906d9 |
| UR_LONG | TC_LONG | passed | 67c323a906d9 |
| UR_LONG_RIGHT | TC_LONG_RIGHT | passed | 67c323a906d9 |
| UR_MAX | TC_MAX | passed | 67c323a906d9 |
| UR_MIN | TC_MIN | passed | 67c323a906d9 |
| UR_PAD | TC_PAD | passed | 67c323a906d9 |
| UR_SAVE_ERROR | TC_SAVE_ERROR | passed | 67c323a906d9 |
| UR_ZERO | TC_ZERO | passed | 67c323a906d9 |
| ER_ADD | TC_ADD | passed | 67c323a906d9 |
| ER_BACK | TC_BACK | passed | 67c323a906d9 |
| ER_BACK_EMPTY | TC_BACK_EMPTY | passed | 67c323a906d9 |
| ER_BACK_ONE | TC_BACK_ONE | passed | 67c323a906d9 |
| ER_BACK_REPEAT | TC_BACK_REPEAT | passed | 67c323a906d9 |
| ER_CANCEL | TC_CANCEL | passed | 67c323a906d9 |
| ER_CLEAR | TC_CLEAR | passed | 67c323a906d9 |
| ER_CLEAR_EMPTY | TC_CLEAR_EMPTY | passed | 67c323a906d9 |
| ER_CLEAR_ONE | TC_CLEAR_ONE | passed | 67c323a906d9 |
| ER_CLEAR_REPEAT | TC_CLEAR_REPEAT | passed | 67c323a906d9 |
| ER_CLOSE_WAIT | TC_CLOSE_WAIT | passed | 67c323a906d9 |
| ER_DIGIT | TC_DIGIT | passed | 67c323a906d9 |
| ER_DIGITS | TC_DIGITS | passed | 67c323a906d9 |
| ER_DIGIT_ONE | TC_DIGIT_ONE | passed | 67c323a906d9 |
| ER_DIGIT_REPEAT | TC_DIGIT_REPEAT | passed | 67c323a906d9 |
| ER_DIV | TC_DIV | passed | 67c323a906d9 |
| ER_DIV_ONE | TC_DIV_ONE | passed | 67c323a906d9 |
| ER_DIV_ZERO | TC_DIV_ZERO | passed | 67c323a906d9 |
| ER_EXTENSION | TC_EXTENSION | passed | 67c323a906d9 |
| ER_INCOMPLETE | TC_INCOMPLETE | passed | 67c323a906d9 |
| ER_MUL | TC_MUL | passed | 67c323a906d9 |
| ER_NEW_LOG | TC_NEW_LOG | passed | 67c323a906d9 |
| ER_NO_DIR | TC_NO_DIR | passed | 67c323a906d9 |
| ER_OPERATOR | TC_OPERATOR | passed | 67c323a906d9 |
| ER_OP_DIVIDE | TC_OP_DIVIDE | passed | 67c323a906d9 |
| ER_OP_MINUS | TC_OP_MINUS | passed | 67c323a906d9 |
| ER_OP_MULTIPLY | TC_OP_MULTIPLY | passed | 67c323a906d9 |
| ER_OVERWRITE | TC_OVERWRITE | passed | 67c323a906d9 |
| ER_PICK | TC_PICK | passed | 67c323a906d9 |
| ER_PROTECT | TC_PROTECT | passed | 67c323a906d9 |
| ER_RELATIVE | TC_RELATIVE | passed | 67c323a906d9 |
| ER_RESPONSE | TC_RESPONSE | passed | 67c323a906d9 |
| ER_RETRY | TC_RETRY | passed | 67c323a906d9 |
| ER_SAME_PATH | TC_SAME_PATH | passed | 67c323a906d9 |
| ER_SAVE_FAIL | TC_SAVE_FAIL | passed | 67c323a906d9 |
| ER_START | TC_START | passed | 67c323a906d9 |
| ER_SUB | TC_SUB | passed | 67c323a906d9 |
| ER_TIMEOUT | TC_TIMEOUT | passed | 67c323a906d9 |
| ER_UPPER | TC_UPPER | passed | 67c323a906d9 |

:::

::::{dropdown} 単体テスト結果レコードの詳細（18件・すべて合格）

:::{dropdown} 合格｜U3-06（UR_ALIAS → TC_ALIAS）出力とログが同一

検証内容　U3-06　出力とログが同一

実行記録　`UnitTests.test_TC_ALIAS` → **passed**


:::

:::{dropdown} 合格｜U3-02（UR_BAD_JSON → TC_BAD_JSON）不正JSON

検証内容　U3-02　不正JSON

実行記録　`UnitTests.test_TC_BAD_JSON` → **passed**


:::

:::{dropdown} 合格｜U3-03（UR_BAD_MODEL → TC_BAD_MODEL）ブロック欠落

検証内容　U3-03　ブロック欠落

実行記録　`UnitTests.test_TC_BAD_MODEL` → **passed**


:::

:::{dropdown} 合格｜U2-01（UR_BLOCK_ADD → TC_BLOCK_ADD）加算の構築

検証内容　U2-01　加算の構築

実行記録　`UnitTests.test_TC_BLOCK_ADD` → **passed**


:::

:::{dropdown} 合格｜U2-04（UR_BLOCK_DIVIDE → TC_BLOCK_DIVIDE）除算の構築

検証内容　U2-04　除算の構築

実行記録　`UnitTests.test_TC_BLOCK_DIVIDE` → **passed**


:::

:::{dropdown} 合格｜U2-03（UR_BLOCK_MULTIPLY → TC_BLOCK_MULTIPLY）乗算の構築

検証内容　U2-03　乗算の構築

実行記録　`UnitTests.test_TC_BLOCK_MULTIPLY` → **passed**


:::

:::{dropdown} 合格｜U2-02（UR_BLOCK_SUBTRACT → TC_BLOCK_SUBTRACT）減算の構築

検証内容　U2-02　減算の構築

実行記録　`UnitTests.test_TC_BLOCK_SUBTRACT` → **passed**


:::

:::{dropdown} 合格｜U1-07（UR_DECIMAL → TC_DECIMAL）小数を拒否

検証内容　U1-07　小数を拒否

実行記録　`UnitTests.test_TC_DECIMAL` → **passed**


:::

:::{dropdown} 合格｜U3-01（UR_EXIT → TC_EXIT）異常終了

検証内容　U3-01　異常終了

実行記録　`UnitTests.test_TC_EXIT` → **passed**


:::

:::{dropdown} 合格｜U1-08（UR_EXTRA → TC_EXTRA）演算子が複数

検証内容　U1-08　演算子が複数

実行記録　`UnitTests.test_TC_EXTRA` → **passed**


:::

:::{dropdown} 合格｜U3-05（UR_LOG_ERROR → TC_LOG_ERROR）ログ先がディレクトリ

検証内容　U3-05　ログ先がディレクトリ

実行記録　`UnitTests.test_TC_LOG_ERROR` → **passed**


:::

:::{dropdown} 合格｜U1-04（UR_LONG → TC_LONG）左辺が5桁

検証内容　U1-04　左辺が5桁

実行記録　`UnitTests.test_TC_LONG` → **passed**


:::

:::{dropdown} 合格｜U1-05（UR_LONG_RIGHT → TC_LONG_RIGHT）右辺が5桁

検証内容　U1-05　右辺が5桁

実行記録　`UnitTests.test_TC_LONG_RIGHT` → **passed**


:::

:::{dropdown} 合格｜U1-02（UR_MAX → TC_MAX）両辺が上限

検証内容　U1-02　両辺が上限

実行記録　`UnitTests.test_TC_MAX` → **passed**


:::

:::{dropdown} 合格｜U1-01（UR_MIN → TC_MIN）最小の整数

検証内容　U1-01　最小の整数

実行記録　`UnitTests.test_TC_MIN` → **passed**


:::

:::{dropdown} 合格｜U1-03（UR_PAD → TC_PAD）先頭ゼロを十進数で解釈

検証内容　U1-03　先頭ゼロを十進数で解釈

実行記録　`UnitTests.test_TC_PAD` → **passed**


:::

:::{dropdown} 合格｜U3-04（UR_SAVE_ERROR → TC_SAVE_ERROR）置換拒否

検証内容　U3-04　置換拒否

実行記録　`UnitTests.test_TC_SAVE_ERROR` → **passed**


:::

:::{dropdown} 合格｜U1-06（UR_ZERO → TC_ZERO）先頭ゼロを含むゼロ除算

検証内容　U1-06　先頭ゼロを含むゼロ除算

実行記録　`UnitTests.test_TC_ZERO` → **passed**


:::

::::

::::{dropdown} 外部テスト結果レコードの詳細（39件・すべて合格）

:::{dropdown} 合格｜E2-01（ER_ADD → TC_ADD）加算モデルの生成

検証内容　E2-01　加算モデルの生成

実行記録　`ExternalTests.test_TC_ADD` → **passed**


:::

:::{dropdown} 合格｜E1-03（ER_BACK → TC_BACK）末尾だけ削除

検証内容　E1-03　末尾だけ削除

実行記録　`ExternalTests.test_TC_BACK` → **passed**


:::

:::{dropdown} 合格｜E1-15（ER_BACK_EMPTY → TC_BACK_EMPTY）空の式表示で削除

検証内容　E1-15　空の式表示で削除

実行記録　`ExternalTests.test_TC_BACK_EMPTY` → **passed**


:::

:::{dropdown} 合格｜E1-16（ER_BACK_ONE → TC_BACK_ONE）1文字の式表示で削除

検証内容　E1-16　1文字の式表示で削除

実行記録　`ExternalTests.test_TC_BACK_ONE` → **passed**


:::

:::{dropdown} 合格｜E1-17（ER_BACK_REPEAT → TC_BACK_REPEAT）複数文字の式表示で連続削除

検証内容　E1-17　複数文字の式表示で連続削除

実行記録　`ExternalTests.test_TC_BACK_REPEAT` → **passed**


:::

:::{dropdown} 合格｜E1-06（ER_CANCEL → TC_CANCEL）キャンセル

検証内容　E1-06　キャンセル

実行記録　`ExternalTests.test_TC_CANCEL` → **passed**


:::

:::{dropdown} 合格｜E1-04（ER_CLEAR → TC_CLEAR）全体を消去

検証内容　E1-04　全体を消去

実行記録　`ExternalTests.test_TC_CLEAR` → **passed**


:::

:::{dropdown} 合格｜E1-18（ER_CLEAR_EMPTY → TC_CLEAR_EMPTY）空の式表示でクリア

検証内容　E1-18　空の式表示でクリア

実行記録　`ExternalTests.test_TC_CLEAR_EMPTY` → **passed**


:::

:::{dropdown} 合格｜E1-19（ER_CLEAR_ONE → TC_CLEAR_ONE）1文字の式表示でクリア

検証内容　E1-19　1文字の式表示でクリア

実行記録　`ExternalTests.test_TC_CLEAR_ONE` → **passed**


:::

:::{dropdown} 合格｜E1-20（ER_CLEAR_REPEAT → TC_CLEAR_REPEAT）複数文字の式表示で連続クリア

検証内容　E1-20　複数文字の式表示で連続クリア

実行記録　`ExternalTests.test_TC_CLEAR_REPEAT` → **passed**


:::

:::{dropdown} 合格｜E4-02（ER_CLOSE_WAIT → TC_CLOSE_WAIT）生成中の終了要求と保存完了待ち

検証内容　E4-02　生成中の終了要求と保存完了待ち

実行記録　`ExternalTests.test_TC_CLOSE_WAIT` → **passed**


:::

:::{dropdown} 合格｜E1-01（ER_DIGIT → TC_DIGIT）数字を順に追記

検証内容　E1-01　数字を順に追記

実行記録　`ExternalTests.test_TC_DIGIT` → **passed**


:::

:::{dropdown} 合格｜E1-08（ER_DIGITS → TC_DIGITS）上限を超える桁数

検証内容　E1-08　上限を超える桁数

実行記録　`ExternalTests.test_TC_DIGITS` → **passed**


:::

:::{dropdown} 合格｜E1-10（ER_DIGIT_ONE → TC_DIGIT_ONE）数字を1回入力

検証内容　E1-10　数字を1回入力

実行記録　`ExternalTests.test_TC_DIGIT_ONE` → **passed**


:::

:::{dropdown} 合格｜E1-11（ER_DIGIT_REPEAT → TC_DIGIT_REPEAT）同じ数字を連続入力

検証内容　E1-11　同じ数字を連続入力

実行記録　`ExternalTests.test_TC_DIGIT_REPEAT` → **passed**


:::

:::{dropdown} 合格｜E2-04（ER_DIV → TC_DIV）除算モデルの生成

検証内容　E2-04　除算モデルの生成

実行記録　`ExternalTests.test_TC_DIV` → **passed**


:::

:::{dropdown} 合格｜E2-05（ER_DIV_ONE → TC_DIV_ONE）除算モデルの生成（除数1）

検証内容　E2-05　除算モデルの生成（除数1）

実行記録　`ExternalTests.test_TC_DIV_ONE` → **passed**


:::

:::{dropdown} 合格｜E1-09（ER_DIV_ZERO → TC_DIV_ZERO）除数がゼロ

検証内容　E1-09　除数がゼロ

実行記録　`ExternalTests.test_TC_DIV_ZERO` → **passed**


:::

:::{dropdown} 合格｜E3-08（ER_EXTENSION → TC_EXTENSION）拡張子.txt

検証内容　E3-08　拡張子.txt

実行記録　`ExternalTests.test_TC_EXTENSION` → **passed**


:::

:::{dropdown} 合格｜E1-07（ER_INCOMPLETE → TC_INCOMPLETE）右辺なし

検証内容　E1-07　右辺なし

実行記録　`ExternalTests.test_TC_INCOMPLETE` → **passed**


:::

:::{dropdown} 合格｜E2-03（ER_MUL → TC_MUL）乗算モデルの生成

検証内容　E2-03　乗算モデルの生成

実行記録　`ExternalTests.test_TC_MUL` → **passed**


:::

:::{dropdown} 合格｜E3-03（ER_NEW_LOG → TC_NEW_LOG）既存モデルを置換して新規記録

検証内容　E3-03　既存モデルを置換して新規記録

実行記録　`ExternalTests.test_TC_NEW_LOG` → **passed**


:::

:::{dropdown} 合格｜E3-09（ER_NO_DIR → TC_NO_DIR）親なし

検証内容　E3-09　親なし

実行記録　`ExternalTests.test_TC_NO_DIR` → **passed**


:::

:::{dropdown} 合格｜E1-02（ER_OPERATOR → TC_OPERATOR）加算キーと内部記号

検証内容　E1-02　加算キーと内部記号

実行記録　`ExternalTests.test_TC_OPERATOR` → **passed**


:::

:::{dropdown} 合格｜E1-14（ER_OP_DIVIDE → TC_OP_DIVIDE）除算キーと内部記号

検証内容　E1-14　除算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_DIVIDE` → **passed**


:::

:::{dropdown} 合格｜E1-12（ER_OP_MINUS → TC_OP_MINUS）減算キーと内部記号

検証内容　E1-12　減算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_MINUS` → **passed**


:::

:::{dropdown} 合格｜E1-13（ER_OP_MULTIPLY → TC_OP_MULTIPLY）乗算キーと内部記号

検証内容　E1-13　乗算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_MULTIPLY` → **passed**


:::

:::{dropdown} 合格｜E3-02（ER_OVERWRITE → TC_OVERWRITE）既存モデルを置換して追記

検証内容　E3-02　既存モデルを置換して追記

実行記録　`ExternalTests.test_TC_OVERWRITE` → **passed**


:::

:::{dropdown} 合格｜E1-05（ER_PICK → TC_PICK）別名を選択

検証内容　E1-05　別名を選択

実行記録　`ExternalTests.test_TC_PICK` → **passed**


:::

:::{dropdown} 合格｜E3-05（ER_PROTECT → TC_PROTECT）ブロック欠落・既存モデルあり

検証内容　E3-05　ブロック欠落・既存モデルあり

実行記録　`ExternalTests.test_TC_PROTECT` → **passed**


:::

:::{dropdown} 合格｜E3-07（ER_RELATIVE → TC_RELATIVE）相対パス

検証内容　E3-07　相対パス

実行記録　`ExternalTests.test_TC_RELATIVE` → **passed**


:::

:::{dropdown} 合格｜E3-04（ER_RESPONSE → TC_RESPONSE）ブロック欠落・既存モデルなし

検証内容　E3-04　ブロック欠落・既存モデルなし

実行記録　`ExternalTests.test_TC_RESPONSE` → **passed**


:::

:::{dropdown} 合格｜E4-01（ER_RETRY → TC_RETRY）生成中の再操作と完了後の復帰

検証内容　E4-01　生成中の再操作と完了後の復帰

実行記録　`ExternalTests.test_TC_RETRY` → **passed**


:::

:::{dropdown} 合格｜E3-12（ER_SAME_PATH → TC_SAME_PATH）モデルとログのパスが競合

検証内容　E3-12　モデルとログのパスが競合

実行記録　`ExternalTests.test_TC_SAME_PATH` → **passed**


:::

:::{dropdown} 合格｜E3-11（ER_SAVE_FAIL → TC_SAVE_FAIL）既存モデルの置換に失敗

検証内容　E3-11　既存モデルの置換に失敗

実行記録　`ExternalTests.test_TC_SAVE_FAIL` → **passed**


:::

:::{dropdown} 合格｜E3-01（ER_START → TC_START）生成と終了を確認

検証内容　E3-01　生成と終了を確認

実行記録　`ExternalTests.test_TC_START` → **passed**


:::

:::{dropdown} 合格｜E2-02（ER_SUB → TC_SUB）減算モデルの生成

検証内容　E2-02　減算モデルの生成

実行記録　`ExternalTests.test_TC_SUB` → **passed**


:::

:::{dropdown} 合格｜E3-06（ER_TIMEOUT → TC_TIMEOUT）応答停止・既存モデルあり

検証内容　E3-06　応答停止・既存モデルあり

実行記録　`ExternalTests.test_TC_TIMEOUT` → **passed**


:::

:::{dropdown} 合格｜E3-10（ER_UPPER → TC_UPPER）拡張子.JSON

検証内容　E3-10　拡張子.JSON

実行記録　`ExternalTests.test_TC_UPPER` → **passed**


:::

::::

:::::

<!-- record_results:records-end -->
