---
orphan: true
---

# 四則演算モデル生成ツールの設計書

::::{dropdown} 本書の概要・設計方針・関連文書を開く

本書は、仕様書（{doc}`spec`）の全37仕様を実現する設計モジュール（`DS_*`・4件）と単体テスト方針を定義する独立した設計書である。各設計から対応する仕様（{doc}`spec`）、対応実装（{doc}`implementation`）、および検証するテスト項目（{doc}`items`）へリンクで辿れる。

:::{dropdown} 設計の読み方と単体テスト方針（design_test）

- **対象仕様との対応**: 各設計カードの `designs`（対象仕様）から、その設計が担当する {doc}`spec` の各仕様へ辿れる。
- **単体テスト方針（`design_test`）**: 設計単位の単体テストを必須とするか（`required`）、外部テストでの確認を主とするか（`optional`）とその判断理由（`test_reason`）を示す。
- **実装との対応**: 各設計カードの「対応実装」から {doc}`implementation` の各実装単位（`IMP_*`）へ辿れる。

:::

:::{dropdown} 関連文書（別文書）

| 役割 | 文書 | 内容 |
|---|---|---|
| 要求仕様書 | {doc}`requirements` | システム全体の要求定義（`REQ_*`） |
| 仕様書 | {doc}`spec` | 本書の設計が実現する仕様定義（`SP_*`） |
| 実装対応表 | {doc}`implementation` | 本書の設計とソースコード・設定ファイルの対応一覧（`IMP_*`） |
| テスト仕様書 | {doc}`index` | 単体テスト仕様・外部テスト仕様とテスト項目一覧（{doc}`items`） |
| 確認・監査用の参照文書 | {doc}`coverage` | トレーサビリティと網羅性の判定、省略・対象外の記録（{doc}`omissions`）、各種調査資料 |
| 影響範囲の探索 | {doc}`explore` | 1件の要求・仕様・設計・実装を起点とした上流・下流の追跡 |
| テスト報告書（版別一覧） | {doc}`report` | ベーステスト仕様書 Ver ごとに作成したテスト報告書の一覧と過去版アーカイブ |

:::

::::

## 設計一覧

:::{dropdown} 設計一覧表を開く（全4件：単体テスト方針・対応実装・テスト項目）

```{needtable}
:style: table
:class: upstream-list
:filter: type == "design"
:columns: id;title as "設計";design_test as "単体テスト方針";implements_back as "対応実装";verifies_back as "検証するテスト項目"
```

:::

(design-form)=
## 入力欄と保存ダイアログ

::::{dropdown} 設計の要点と定義を開く（DS_FORM｜対象仕様 6件・単体テスト optional）

式と保存先を独立した文字列として保持し、参照ダイアログの確定・取消に応じて出力先を更新する。単体テスト方針は `optional`。

:::{dropdown} DS_FORM｜設計定義の詳細

```{design} 入力欄と保存ダイアログ
:id: DS_FORM
:designs: SP_DIGIT, SP_OPERATOR, SP_BACK, SP_CLEAR, SP_PICK, SP_CANCEL
:design_test: optional
:test_reason: キー操作の結果を画面で確認できる。

式と保存先を別の文字列として保持し、参照ダイアログが空文字列を返したときは保存先を更新しない。
```

:::

::::

(design-parse)=
## 式の分解と検証

::::{dropdown} 設計の要点と定義を開く（DS_PARSE｜対象仕様 3件・単体テスト required）

ASCII 数字1〜4桁と演算子1個の書式を照合し、十進整数へ変換したうえで除数を検査する。単体テスト方針は `required`。

:::{dropdown} DS_PARSE｜設計定義の詳細

```{design} 式の分解と検証
:id: DS_PARSE
:designs: SP_SYNTAX, SP_LIMIT, SP_ZERO
:design_test: required
:test_reason: 両辺の桁・記号・先頭ゼロを画面で総当たりせず、解析関数で境界を切り分ける。

式全体を ASCII 数字1〜4桁、演算子1個、ASCII 数字1〜4桁の順で照合する。両辺を十進整数に変換してから除数を検査する。
```

:::

::::

(design-model)=
## 定数2個と演算・出力ブロックの配置

::::{dropdown} 設計の要点と定義を開く（DS_MODEL｜対象仕様 8件・単体テスト required）

整数2個と演算子から、`blocks` と `lines` を持つ模擬モデル JSON を構築する。単体テスト方針は `required`。

:::{dropdown} DS_MODEL｜設計定義の詳細

```{design} 定数2個と演算・出力ブロックの配置
:id: DS_MODEL
:designs: SP_ADD, SP_SUB, SP_MUL, SP_DIV, SP_CONSTANT, SP_WIRE, SP_LAYOUT, SP_PREVIEW
:design_test: required
:test_reason: 画面上で重なる可能性がある端子順と座標は、モデル構築関数の戻り値で正確に判定する。

整数2個と演算子を受け取り、ブロックの配列 blocks と有向接続の配列 lines を持つ JSON を返す。式を数値に畳み込まず、減算や除算でも左辺から第1端子に接続する。
```

:::

::::

(design-run)=
## 生成ジョブの実行、終了待ちと保存

::::{dropdown} 設計の要点と定義を開く（DS_RUN｜対象仕様 20件・単体テスト optional）

バックグラウンド処理でスタブを実行・回収し、契約照合後に一時ファイル置換でモデルを保存して経過をログへ記録する。単体テスト方針は `optional`。

:::{dropdown} DS_RUN｜設計定義の詳細

```{design} 生成ジョブの実行、終了待ちと保存
:id: DS_RUN
:designs: SP_START, SP_BUSY, SP_CLOSE, SP_SAVE, SP_REPLACE, SP_COMPLETE, SP_ABSOLUTE, SP_SUFFIX, SP_FOLDER, SP_RESPONSE, SP_TIMEOUT, SP_PRESERVE, SP_LOG, SP_APPEND, SP_ERROR_LOG, SP_SAVE_ERROR, SP_CONFLICT, SP_DEADLINE, SP_WAIT_CLOSE, SP_INI
:design_test: optional
:test_reason: 外部から画面、生成物、子プロセスとログを照合できる。

GUI のバックグラウンド処理がスタブに要求を送り、応答契約を照合する。子プロセスを回収した後、出力先と同じフォルダの一時ファイルを置換する。起動、応答確認、終了確認、保存結果を1行ずつ記録する。
```

:::

::::
