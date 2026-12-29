---
orphan: true
---

# 四則演算モデル生成ツールの設計書

::::{dropdown} 概要

{doc}`仕様書 <spec>` の各仕様を実現するモジュール構成と単体テスト方針を定義する。実装との対応は {doc}`実装対応表 <implementation>`、検証項目は {doc}`テスト項目一覧 <items>` を参照する。

:::{dropdown} 単体テスト方針

`design_test` は、設計単位の単体テストを必須とする場合を `required`、外部テストでの確認を主とする場合を `optional` とし、判断理由を `test_reason` に記す。

:::

:::{dropdown} 関連文書

| 役割 | 文書 | 内容 |
|---|---|---|
| 仕様書 | {doc}`spec` | 本書の設計が実現する仕様定義（`SP_*`） |
| 実装対応表 | {doc}`implementation` | 本書の設計とソースコード・設定ファイルの対応一覧（`IMP_*`） |
| テスト項目一覧 | {doc}`items` | 本書の設計を検証するテスト項目の詳細 |

:::

::::

## 設計一覧

:::{dropdown} 1. 設計一覧

```{needtable}
:style: table
:class: upstream-list
:filter: type == "design"
:columns: id;title as "設計";design_test as "単体テスト方針";implements_back as "対応実装";verifies_back as "検証するテスト項目"
```

:::

(design-form)=
## 入力欄と保存ダイアログ

::::{dropdown} 2. 入力欄と保存ダイアログ

:::{dropdown} 2.1. DS_FORM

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

::::{dropdown} 3. 式の分解と検証

:::{dropdown} 3.1. DS_PARSE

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

::::{dropdown} 4. ブロック配置

:::{dropdown} 4.1. DS_MODEL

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

::::{dropdown} 5. 生成実行と保存

:::{dropdown} 5.1. DS_RUN

```{design} 生成ジョブの実行、終了待ちと保存
:id: DS_RUN
:designs: SP_START, SP_BUSY, SP_CLOSE, SP_SAVE, SP_REPLACE, SP_COMPLETE, SP_ABSOLUTE, SP_SUFFIX, SP_FOLDER, SP_RESPONSE, SP_TIMEOUT, SP_PRESERVE, SP_LOG, SP_APPEND, SP_ERROR_LOG, SP_SAVE_ERROR, SP_CONFLICT, SP_DEADLINE, SP_WAIT_CLOSE, SP_INI
:design_test: optional
:test_reason: 外部から画面、生成物、子プロセスとログを照合できる。

GUI のバックグラウンド処理がスタブに要求を送り、応答契約を照合する。子プロセスを回収した後、出力先と同じフォルダの一時ファイルを置換する。起動、応答確認、終了確認、保存結果を1行ずつ記録する。
```

:::

::::
