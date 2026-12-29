---
orphan: true
---

# テスト報告書（ベーステスト仕様書 Ver: 4b483cb8ee99）

(report-4b483cb8ee99-cover)=
## 表紙シート

::::{dropdown} 1. 表紙シート

<!-- record_results:cover-start -->

| 項目 | 内容 |
|---|---|
| 文書名 | 四則演算モデル生成ツールのテスト報告書（ベーステスト仕様書 Ver: `4b483cb8ee99`） |
| 版区分 | 現行版（版別一覧・過去版アーカイブは {doc}`report` を参照） |
| 上位文書（テスト仕様書） | {doc}`index`（単体テスト仕様 U1〜U3・外部テスト仕様 E1〜E4・テスト項目一覧 {doc}`items`） |
| 土台のテスト仕様書 Ver | `4b483cb8ee99`（仕様原稿・テストコードから算出する `spec_rev`） |
| テスト対象 Ver | `67c323a906d9`（ツール一式から算出する `tool_ver`） |
| 実行回（UTC） | `20261229T043255.230633Z` |
| 実行環境 | `Linux-Python3.11.15-Tk-MATLAB-stub` |
| 結果サマリ | **合格 57件** / **不合格 0件** / **実行エラー 0件** / **未実施 0件**（単体 18件・外部 39件） |

<!-- record_results:cover-end -->

:::{dropdown} 1.1. テスト方針

- 要求仕様書（{doc}`requirements`）・仕様書（{doc}`spec`）・設計書（{doc}`design`）・実装対応表（{doc}`implementation`）に対応づけたテスト仕様書（{doc}`index`・ベース Ver: `4b483cb8ee99`）を上位文書とし、単体テスト（U1〜U3）と外部テスト（E1〜E4）の実行結果を記録・報告する。
- 単体テストでは境界値分析・同値分割・エラー推測により、式の解析関数・モデル構築関数・生成エンジンの異常応答を関数単位で切り分けて検証する。
- 外部テストでは Tk の GUI 画面を起動してボタンと入力欄を操作し、別プロセスの Python 製 MATLAB スタブを通じて保存 JSON・画面プレビュー・子プロセス回収・ログ順序を検証する。
- テスト仕様書そのものには実行結果を記載せず、テスト仕様書のベース版ごとに1冊ずつ作成する本書（テスト報告書）の項目表に「結果」「対象外の理由」「テスト対象の版（Ver）」の3列を加えて記録する。

:::

:::{dropdown} 1.2. テスト範囲

- **実施対象（全57件）**:
  - 単体テスト（18件）: U1 式の解析（8件）、U2 ブロックの構築（4件）、U3 生成処理の異常応答（6件）
  - 外部テスト（39件）: E1 式の入力と出力先の選択（20件）、E2 四則演算モデルの生成（5件）、E3 起動・終了とファイル出力（12件）、E4 起動設定と生成中の操作（2件）
- **対象外・省略範囲（全8件・すべて承認済み）**:
  - 実行対象外（3件）: Windows 起動ランチャー `run.bat` の実行（{need}`WV_WINDOWS <WV_WINDOWS>`）、OS ネイティブのファイル選択ダイアログ描画操作（戻り値差し替えで代替、{need}`WV_DIALOG <WV_DIALOG>`）、実 MATLAB・Simulink との接続（{need}`WV_MATLAB <WV_MATLAB>`）
  - 理由付き組み合わせ省略（5件・9通り）: {need}`WV_DELETE <WV_DELETE>`、{need}`WV_CLEAR <WV_CLEAR>`、{need}`WV_RIGHT_ONE <WV_RIGHT_ONE>`、{need}`WV_LOG_ONLY <WV_LOG_ONLY>`、{need}`WV_TIMEOUT_NEW <WV_TIMEOUT_NEW>`
  - 各項目のリスク・代替確認・見直し条件は {doc}`omissions` に記載する。

:::

:::{dropdown} 1.3. 実行前提と版算出

外部テストは Tk の画面を起動し、ボタンと入力欄を操作する。ファイル選択では OS のダイアログの戻り値を指定する。モデル生成には別プロセスの Python 製 MATLAB スタブを使う。実際の MATLAB、Simulink、Windows バッチは今回の実行対象外である。

`python tests/record_results.py` が実行した unittest の結果である。テスト対象 Ver（`tool_ver`）はツール一式、土台のテスト仕様書 Ver（`spec_rev`）は仕様原稿とテストコードの内容から算出する。

:::

:::{dropdown} 1.4. 関連文書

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

(report-4b483cb8ee99-common-settings)=
## 共通設定と期待値の表記

::::{dropdown} 2. 共通設定と表記

項目表で明記しない条件および「—」のセルは共通設定に従う。テスト仕様書の {ref}`common-settings` および {ref}`expected-notation` と同一の前提を適用する。

:::{dropdown} 2.1. 共通設定

| 項目 | 共通値 | 備考 |
|---|---|---|
| 入力式 | {{ defaults.formula }} | 左辺 8、演算 {{ defaults.operator_name }}、右辺 {{ defaults.right_value }} |
| 出力先 | 一時フォルダ内の `model.json` | 書き込み可能な絶対パス |
| 既存モデル | なし | 「あり」の項目では置換・保持を判別できるファイルを用意する |
| 既存ログ | なし | 「あり」の項目では追記を判別できるファイルを用意する |
| 生成操作 | 1回 | 編集・ファイル選択のみの節では実行しない |
| 応答期限 | 10秒 | タイムアウト試験の短縮値は項目表の前に対象の No. とともに記載する |

:::

:::{dropdown} 2.2. 期待値の表記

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

:::::{dropdown} 3.1. U1 式の解析

上位テスト仕様: {need}`UT_PARSE <UT_PARSE>`（{doc}`features/parse`・全8件）。

::::{dropdown} 3.1.1. 整数の範囲と桁数

観点定義: {need}`TV_LIMIT <TV_LIMIT>`（4件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_LIMIT)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_LIMIT)
:sort: case_no
```

:::

::::

::::{dropdown} 3.1.2. 先頭ゼロと数値変換

観点定義: {need}`TV_ZERO <TV_ZERO>`（2件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_ZERO)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_ZERO)
:sort: case_no
```

:::

::::

::::{dropdown} 3.1.3. 構文違反

観点定義: {need}`TV_SYNTAX <TV_SYNTAX>`（2件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_PARSE,TV_SYNTAX)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(UT_PARSE,TV_SYNTAX)
:sort: case_no
```

:::

::::

:::::

### U2　ブロックの構築

:::::{dropdown} 3.2. U2 ブロックの構築

上位テスト仕様: {need}`UT_MODEL <UT_MODEL>`（{doc}`features/blocks`・全4件）。

::::{dropdown} 3.2.1. 演算子と端子順

観点定義: {need}`TV_BLOCK <TV_BLOCK>`（4件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(UT_MODEL,TV_BLOCK)
:sort: case_no
```

:::

::::

:::::

### U3　生成処理の異常応答

:::::{dropdown} 3.3. U3 生成処理の異常応答

上位テスト仕様: {need}`UT_RUN <UT_RUN>`（{doc}`features/engine`・全6件）。

::::{dropdown} 3.3.1. スタブの終了と応答

観点定義: {need}`TV_RESPONSE <TV_RESPONSE>`（3件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_RESPONSE)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(UT_RUN,TV_RESPONSE)
:sort: case_no
```

:::

::::

::::{dropdown} 3.3.2. モデル保存とログ出力

観点定義: {need}`TV_STORAGE <TV_STORAGE>`（3件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(UT_RUN,TV_STORAGE)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(UT_RUN,TV_STORAGE)
:sort: case_no
```

:::

::::

:::::

## 外部テスト報告

### E1　式の入力と出力先の選択

:::::{dropdown} 4.1. E1 式の入力と出力先

上位テスト仕様: {need}`TS_INPUT <TS_INPUT>`（{doc}`features/input`・全20件）。

::::{dropdown} 4.1.1. 数字入力

観点定義: {need}`TV_DIGIT <TV_DIGIT>`（3件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DIGIT)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DIGIT)
:sort: case_no
```

:::

::::

::::{dropdown} 4.1.2. 演算キー

観点定義: {need}`TV_OPERATOR <TV_OPERATOR>`（4件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_OPERATOR)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_OPERATOR)
:sort: case_no
```

:::

::::

::::{dropdown} 4.1.3. 1字削除

観点定義: {need}`TV_DELETE <TV_DELETE>`（4件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DELETE)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_DELETE)
:sort: case_no
```

:::

::::

::::{dropdown} 4.1.4. 全消去

観点定義: {need}`TV_CLEAR <TV_CLEAR>`（4件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_CLEAR)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_CLEAR)
:sort: case_no
```

:::

::::

::::{dropdown} 4.1.5. ファイル選択

観点定義: {need}`TV_PICK <TV_PICK>`（2件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_PICK)
:sort: case_no
```

:::

::::

::::{dropdown} 4.1.6. 入力不備の通知

観点定義: {need}`TV_REJECT <TV_REJECT>`（3件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_INPUT,TV_REJECT)
:sort: case_no
```

:::

::::

:::::

### E2　四則演算モデルの生成

:::::{dropdown} 4.2. E2 四則演算モデル生成

上位テスト仕様: {need}`TS_MODEL <TS_MODEL>`（{doc}`features/model`・全5件）。

::::{dropdown} 4.2.1. 演算種別と除数境界

観点定義: {need}`TV_MODEL <TV_MODEL>`（5件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_MODEL,TV_MODEL)
:sort: case_no
```

:::

::::

:::::

### E3　起動・終了とファイル出力

:::::{dropdown} 4.3. E3 起動・終了と出力

上位テスト仕様: {need}`TS_RUN <TS_RUN>`（{doc}`features/run`・全12件）。

::::{dropdown} 4.3.1. 初回生成と上書き

観点定義: {need}`TV_SAVE <TV_SAVE>`（3件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_SAVE)
:sort: case_no
```

:::

::::

::::{dropdown} 4.3.2. 異常とタイムアウト

観点定義: {need}`TV_STOP <TV_STOP>`（3件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_STOP)
:sort: case_no
```

:::

::::

::::{dropdown} 4.3.3. 保存先の受付条件

観点定義: {need}`TV_PATH <TV_PATH>`（4件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_PATH)
:sort: case_no
```

:::

::::

::::{dropdown} 4.3.4. 保存失敗とパス競合

観点定義: {need}`TV_WRITE <TV_WRITE>`（2件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_RUN,TV_WRITE)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_RUN,TV_WRITE)
:sort: case_no
```

:::

::::

:::::

### E4　起動設定と生成中の操作

:::::{dropdown} 4.4. E4 起動設定と操作制御

上位テスト仕様: {need}`TS_SESSION <TS_SESSION>`（{doc}`features/session`・全2件）。

::::{dropdown} 4.4.1. 起動設定と操作制御

観点定義: {need}`TV_SESSION <TV_SESSION>`（2件）。

:::{dropdown} 観点表

**観点表**

```{needtable}
:class: review-matrix
:style: table
:filter-func: matrix.select(TS_SESSION,TV_SESSION)
:sort: case_no
```

:::

:::{dropdown} 項目表

```{needtable}
:class: report-items
:style: table
:filter-func: matrix.select(TS_SESSION,TV_SESSION)
:sort: case_no
```

:::

::::

:::::

## 対象外・省略の報告

::::{dropdown} 5. 対象外・省略の報告

実行対象外 3件・組み合わせ省略 5件（計8件）を報告する。いずれも合格には数えない。リスク・代替確認・見直し条件の詳細は {doc}`omissions` を参照する。

:::{dropdown} 5.1. 対象外・省略一覧

```{needtable}
:style: table
:filter: type == "waiver"
:columns: id;title as "対象外・省略項目";waives as "対象";reason as "理由";approval as "承認"
```

:::

::::

## 実行結果レコード

<!-- record_results:records-start -->

:::::{dropdown} 6. 実行結果レコード

全57件（単体 18件／外部 39件）。

:::{dropdown} 6.1. 一覧表

```{needtable}
:style: table
:filter: type in ("unit_result", "external_result") and spec_rev == "4b483cb8ee99" and tool_ver == "67c323a906d9" and run == "20261229T043255.230633Z" and env == "Linux-Python3.11.15-Tk-MATLAB-stub"
:columns: id;records as "項目";type_name as "種別";verdict as "判定";tool_ver as "テスト対象の版（Ver）"
```

:::

::::{dropdown} 6.2. 単体テスト

全18件（すべて合格）。

:::{dropdown} 合格｜U3-06

```{unit_result} 合格 · TC_ALIAS
:id: UR_ALIAS
:records: TC_ALIAS
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U3-06　出力とログが同一

実行記録　`UnitTests.test_TC_ALIAS` → **passed**
```

:::

:::{dropdown} 合格｜U3-02

```{unit_result} 合格 · TC_BAD_JSON
:id: UR_BAD_JSON
:records: TC_BAD_JSON
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U3-02　不正JSON

実行記録　`UnitTests.test_TC_BAD_JSON` → **passed**
```

:::

:::{dropdown} 合格｜U3-03

```{unit_result} 合格 · TC_BAD_MODEL
:id: UR_BAD_MODEL
:records: TC_BAD_MODEL
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U3-03　ブロック欠落

実行記録　`UnitTests.test_TC_BAD_MODEL` → **passed**
```

:::

:::{dropdown} 合格｜U2-01

```{unit_result} 合格 · TC_BLOCK_ADD
:id: UR_BLOCK_ADD
:records: TC_BLOCK_ADD
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U2-01　加算の構築

実行記録　`UnitTests.test_TC_BLOCK_ADD` → **passed**
```

:::

:::{dropdown} 合格｜U2-04

```{unit_result} 合格 · TC_BLOCK_DIVIDE
:id: UR_BLOCK_DIVIDE
:records: TC_BLOCK_DIVIDE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U2-04　除算の構築

実行記録　`UnitTests.test_TC_BLOCK_DIVIDE` → **passed**
```

:::

:::{dropdown} 合格｜U2-03

```{unit_result} 合格 · TC_BLOCK_MULTIPLY
:id: UR_BLOCK_MULTIPLY
:records: TC_BLOCK_MULTIPLY
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U2-03　乗算の構築

実行記録　`UnitTests.test_TC_BLOCK_MULTIPLY` → **passed**
```

:::

:::{dropdown} 合格｜U2-02

```{unit_result} 合格 · TC_BLOCK_SUBTRACT
:id: UR_BLOCK_SUBTRACT
:records: TC_BLOCK_SUBTRACT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U2-02　減算の構築

実行記録　`UnitTests.test_TC_BLOCK_SUBTRACT` → **passed**
```

:::

:::{dropdown} 合格｜U1-07

```{unit_result} 合格 · TC_DECIMAL
:id: UR_DECIMAL
:records: TC_DECIMAL
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U1-07　小数を拒否

実行記録　`UnitTests.test_TC_DECIMAL` → **passed**
```

:::

:::{dropdown} 合格｜U3-01

```{unit_result} 合格 · TC_EXIT
:id: UR_EXIT
:records: TC_EXIT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U3-01　異常終了

実行記録　`UnitTests.test_TC_EXIT` → **passed**
```

:::

:::{dropdown} 合格｜U1-08

```{unit_result} 合格 · TC_EXTRA
:id: UR_EXTRA
:records: TC_EXTRA
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U1-08　演算子が複数

実行記録　`UnitTests.test_TC_EXTRA` → **passed**
```

:::

:::{dropdown} 合格｜U3-05

```{unit_result} 合格 · TC_LOG_ERROR
:id: UR_LOG_ERROR
:records: TC_LOG_ERROR
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U3-05　ログ先がディレクトリ

実行記録　`UnitTests.test_TC_LOG_ERROR` → **passed**
```

:::

:::{dropdown} 合格｜U1-04

```{unit_result} 合格 · TC_LONG
:id: UR_LONG
:records: TC_LONG
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U1-04　左辺が5桁

実行記録　`UnitTests.test_TC_LONG` → **passed**
```

:::

:::{dropdown} 合格｜U1-05

```{unit_result} 合格 · TC_LONG_RIGHT
:id: UR_LONG_RIGHT
:records: TC_LONG_RIGHT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U1-05　右辺が5桁

実行記録　`UnitTests.test_TC_LONG_RIGHT` → **passed**
```

:::

:::{dropdown} 合格｜U1-02

```{unit_result} 合格 · TC_MAX
:id: UR_MAX
:records: TC_MAX
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U1-02　両辺が上限

実行記録　`UnitTests.test_TC_MAX` → **passed**
```

:::

:::{dropdown} 合格｜U1-01

```{unit_result} 合格 · TC_MIN
:id: UR_MIN
:records: TC_MIN
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U1-01　最小の整数

実行記録　`UnitTests.test_TC_MIN` → **passed**
```

:::

:::{dropdown} 合格｜U1-03

```{unit_result} 合格 · TC_PAD
:id: UR_PAD
:records: TC_PAD
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U1-03　先頭ゼロを十進数で解釈

実行記録　`UnitTests.test_TC_PAD` → **passed**
```

:::

:::{dropdown} 合格｜U3-04

```{unit_result} 合格 · TC_SAVE_ERROR
:id: UR_SAVE_ERROR
:records: TC_SAVE_ERROR
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U3-04　置換拒否

実行記録　`UnitTests.test_TC_SAVE_ERROR` → **passed**
```

:::

:::{dropdown} 合格｜U1-06

```{unit_result} 合格 · TC_ZERO
:id: UR_ZERO
:records: TC_ZERO
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　U1-06　先頭ゼロを含むゼロ除算

実行記録　`UnitTests.test_TC_ZERO` → **passed**
```

:::

::::

::::{dropdown} 6.3. 外部テスト

全39件（すべて合格）。

:::{dropdown} 合格｜E2-01

```{external_result} 合格 · TC_ADD
:id: ER_ADD
:records: TC_ADD
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E2-01　加算モデルの生成

実行記録　`ExternalTests.test_TC_ADD` → **passed**
```

:::

:::{dropdown} 合格｜E1-03

```{external_result} 合格 · TC_BACK
:id: ER_BACK
:records: TC_BACK
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-03　末尾だけ削除

実行記録　`ExternalTests.test_TC_BACK` → **passed**
```

:::

:::{dropdown} 合格｜E1-15

```{external_result} 合格 · TC_BACK_EMPTY
:id: ER_BACK_EMPTY
:records: TC_BACK_EMPTY
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-15　空の式表示で削除

実行記録　`ExternalTests.test_TC_BACK_EMPTY` → **passed**
```

:::

:::{dropdown} 合格｜E1-16

```{external_result} 合格 · TC_BACK_ONE
:id: ER_BACK_ONE
:records: TC_BACK_ONE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-16　1文字の式表示で削除

実行記録　`ExternalTests.test_TC_BACK_ONE` → **passed**
```

:::

:::{dropdown} 合格｜E1-17

```{external_result} 合格 · TC_BACK_REPEAT
:id: ER_BACK_REPEAT
:records: TC_BACK_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-17　複数文字の式表示で連続削除

実行記録　`ExternalTests.test_TC_BACK_REPEAT` → **passed**
```

:::

:::{dropdown} 合格｜E1-06

```{external_result} 合格 · TC_CANCEL
:id: ER_CANCEL
:records: TC_CANCEL
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-06　キャンセル

実行記録　`ExternalTests.test_TC_CANCEL` → **passed**
```

:::

:::{dropdown} 合格｜E1-04

```{external_result} 合格 · TC_CLEAR
:id: ER_CLEAR
:records: TC_CLEAR
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-04　全体を消去

実行記録　`ExternalTests.test_TC_CLEAR` → **passed**
```

:::

:::{dropdown} 合格｜E1-18

```{external_result} 合格 · TC_CLEAR_EMPTY
:id: ER_CLEAR_EMPTY
:records: TC_CLEAR_EMPTY
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-18　空の式表示でクリア

実行記録　`ExternalTests.test_TC_CLEAR_EMPTY` → **passed**
```

:::

:::{dropdown} 合格｜E1-19

```{external_result} 合格 · TC_CLEAR_ONE
:id: ER_CLEAR_ONE
:records: TC_CLEAR_ONE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-19　1文字の式表示でクリア

実行記録　`ExternalTests.test_TC_CLEAR_ONE` → **passed**
```

:::

:::{dropdown} 合格｜E1-20

```{external_result} 合格 · TC_CLEAR_REPEAT
:id: ER_CLEAR_REPEAT
:records: TC_CLEAR_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-20　複数文字の式表示で連続クリア

実行記録　`ExternalTests.test_TC_CLEAR_REPEAT` → **passed**
```

:::

:::{dropdown} 合格｜E4-02

```{external_result} 合格 · TC_CLOSE_WAIT
:id: ER_CLOSE_WAIT
:records: TC_CLOSE_WAIT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E4-02　生成中の終了要求と保存完了待ち

実行記録　`ExternalTests.test_TC_CLOSE_WAIT` → **passed**
```

:::

:::{dropdown} 合格｜E1-01

```{external_result} 合格 · TC_DIGIT
:id: ER_DIGIT
:records: TC_DIGIT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-01　数字を順に追記

実行記録　`ExternalTests.test_TC_DIGIT` → **passed**
```

:::

:::{dropdown} 合格｜E1-08

```{external_result} 合格 · TC_DIGITS
:id: ER_DIGITS
:records: TC_DIGITS
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-08　上限を超える桁数

実行記録　`ExternalTests.test_TC_DIGITS` → **passed**
```

:::

:::{dropdown} 合格｜E1-10

```{external_result} 合格 · TC_DIGIT_ONE
:id: ER_DIGIT_ONE
:records: TC_DIGIT_ONE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-10　数字を1回入力

実行記録　`ExternalTests.test_TC_DIGIT_ONE` → **passed**
```

:::

:::{dropdown} 合格｜E1-11

```{external_result} 合格 · TC_DIGIT_REPEAT
:id: ER_DIGIT_REPEAT
:records: TC_DIGIT_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-11　同じ数字を連続入力

実行記録　`ExternalTests.test_TC_DIGIT_REPEAT` → **passed**
```

:::

:::{dropdown} 合格｜E2-04

```{external_result} 合格 · TC_DIV
:id: ER_DIV
:records: TC_DIV
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E2-04　除算モデルの生成

実行記録　`ExternalTests.test_TC_DIV` → **passed**
```

:::

:::{dropdown} 合格｜E2-05

```{external_result} 合格 · TC_DIV_ONE
:id: ER_DIV_ONE
:records: TC_DIV_ONE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E2-05　除算モデルの生成（除数1）

実行記録　`ExternalTests.test_TC_DIV_ONE` → **passed**
```

:::

:::{dropdown} 合格｜E1-09

```{external_result} 合格 · TC_DIV_ZERO
:id: ER_DIV_ZERO
:records: TC_DIV_ZERO
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-09　除数がゼロ

実行記録　`ExternalTests.test_TC_DIV_ZERO` → **passed**
```

:::

:::{dropdown} 合格｜E3-08

```{external_result} 合格 · TC_EXTENSION
:id: ER_EXTENSION
:records: TC_EXTENSION
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-08　拡張子.txt

実行記録　`ExternalTests.test_TC_EXTENSION` → **passed**
```

:::

:::{dropdown} 合格｜E1-07

```{external_result} 合格 · TC_INCOMPLETE
:id: ER_INCOMPLETE
:records: TC_INCOMPLETE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-07　右辺なし

実行記録　`ExternalTests.test_TC_INCOMPLETE` → **passed**
```

:::

:::{dropdown} 合格｜E2-03

```{external_result} 合格 · TC_MUL
:id: ER_MUL
:records: TC_MUL
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E2-03　乗算モデルの生成

実行記録　`ExternalTests.test_TC_MUL` → **passed**
```

:::

:::{dropdown} 合格｜E3-03

```{external_result} 合格 · TC_NEW_LOG
:id: ER_NEW_LOG
:records: TC_NEW_LOG
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-03　既存モデルを置換して新規記録

実行記録　`ExternalTests.test_TC_NEW_LOG` → **passed**
```

:::

:::{dropdown} 合格｜E3-09

```{external_result} 合格 · TC_NO_DIR
:id: ER_NO_DIR
:records: TC_NO_DIR
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-09　親なし

実行記録　`ExternalTests.test_TC_NO_DIR` → **passed**
```

:::

:::{dropdown} 合格｜E1-02

```{external_result} 合格 · TC_OPERATOR
:id: ER_OPERATOR
:records: TC_OPERATOR
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-02　加算キーと内部記号

実行記録　`ExternalTests.test_TC_OPERATOR` → **passed**
```

:::

:::{dropdown} 合格｜E1-14

```{external_result} 合格 · TC_OP_DIVIDE
:id: ER_OP_DIVIDE
:records: TC_OP_DIVIDE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-14　除算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_DIVIDE` → **passed**
```

:::

:::{dropdown} 合格｜E1-12

```{external_result} 合格 · TC_OP_MINUS
:id: ER_OP_MINUS
:records: TC_OP_MINUS
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-12　減算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_MINUS` → **passed**
```

:::

:::{dropdown} 合格｜E1-13

```{external_result} 合格 · TC_OP_MULTIPLY
:id: ER_OP_MULTIPLY
:records: TC_OP_MULTIPLY
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-13　乗算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_MULTIPLY` → **passed**
```

:::

:::{dropdown} 合格｜E3-02

```{external_result} 合格 · TC_OVERWRITE
:id: ER_OVERWRITE
:records: TC_OVERWRITE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-02　既存モデルを置換して追記

実行記録　`ExternalTests.test_TC_OVERWRITE` → **passed**
```

:::

:::{dropdown} 合格｜E1-05

```{external_result} 合格 · TC_PICK
:id: ER_PICK
:records: TC_PICK
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E1-05　別名を選択

実行記録　`ExternalTests.test_TC_PICK` → **passed**
```

:::

:::{dropdown} 合格｜E3-05

```{external_result} 合格 · TC_PROTECT
:id: ER_PROTECT
:records: TC_PROTECT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-05　ブロック欠落・既存モデルあり

実行記録　`ExternalTests.test_TC_PROTECT` → **passed**
```

:::

:::{dropdown} 合格｜E3-07

```{external_result} 合格 · TC_RELATIVE
:id: ER_RELATIVE
:records: TC_RELATIVE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-07　相対パス

実行記録　`ExternalTests.test_TC_RELATIVE` → **passed**
```

:::

:::{dropdown} 合格｜E3-04

```{external_result} 合格 · TC_RESPONSE
:id: ER_RESPONSE
:records: TC_RESPONSE
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-04　ブロック欠落・既存モデルなし

実行記録　`ExternalTests.test_TC_RESPONSE` → **passed**
```

:::

:::{dropdown} 合格｜E4-01

```{external_result} 合格 · TC_RETRY
:id: ER_RETRY
:records: TC_RETRY
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E4-01　生成中の再操作と完了後の復帰

実行記録　`ExternalTests.test_TC_RETRY` → **passed**
```

:::

:::{dropdown} 合格｜E3-12

```{external_result} 合格 · TC_SAME_PATH
:id: ER_SAME_PATH
:records: TC_SAME_PATH
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-12　モデルとログのパスが競合

実行記録　`ExternalTests.test_TC_SAME_PATH` → **passed**
```

:::

:::{dropdown} 合格｜E3-11

```{external_result} 合格 · TC_SAVE_FAIL
:id: ER_SAVE_FAIL
:records: TC_SAVE_FAIL
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-11　既存モデルの置換に失敗

実行記録　`ExternalTests.test_TC_SAVE_FAIL` → **passed**
```

:::

:::{dropdown} 合格｜E3-01

```{external_result} 合格 · TC_START
:id: ER_START
:records: TC_START
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-01　生成と終了を確認

実行記録　`ExternalTests.test_TC_START` → **passed**
```

:::

:::{dropdown} 合格｜E2-02

```{external_result} 合格 · TC_SUB
:id: ER_SUB
:records: TC_SUB
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E2-02　減算モデルの生成

実行記録　`ExternalTests.test_TC_SUB` → **passed**
```

:::

:::{dropdown} 合格｜E3-06

```{external_result} 合格 · TC_TIMEOUT
:id: ER_TIMEOUT
:records: TC_TIMEOUT
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-06　応答停止・既存モデルあり

実行記録　`ExternalTests.test_TC_TIMEOUT` → **passed**
```

:::

:::{dropdown} 合格｜E3-10

```{external_result} 合格 · TC_UPPER
:id: ER_UPPER
:records: TC_UPPER
:tool_ver: 67c323a906d9
:spec_rev: 4b483cb8ee99
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T043255.230633Z
:verdict: passed

検証内容　E3-10　拡張子.JSON

実行記録　`ExternalTests.test_TC_UPPER` → **passed**
```

:::

::::

:::::

<!-- record_results:records-end -->
