---
orphan: true
---

# 四則演算モデル生成ツールの実装対応表

::::{dropdown} 本書の概要・関連文書を開く

本書は、設計書（{doc}`design`）の各設計モジュールと、実際のソースコード・設定ファイル（`tool/` 配下5ファイル・7実装単位 `IMP_*`）の対応を示す独立した文書である。各実装単位から対応する設計（{doc}`design`）、検証するテスト項目（{doc}`items`）、および省略・対象外の記録（{doc}`omissions`）へリンクで辿れる。

:::{dropdown} 関連文書（別文書）

| 役割 | 文書 | 内容 |
|---|---|---|
| 要求仕様書 | {doc}`requirements` | システム全体の要求定義（`REQ_*`） |
| 仕様書 | {doc}`spec` | 要求を具体化した仕様定義（`SP_*`） |
| 設計書 | {doc}`design` | 本書の実装の上流となる設計定義（`DS_*`） |
| テスト仕様書 | {doc}`index` | 単体テスト仕様・外部テスト仕様とテスト項目一覧（{doc}`items`） |
| 確認・監査用の参照文書 | {doc}`coverage` | トレーサビリティと網羅性の判定、省略・対象外の記録（{doc}`omissions`）、各種調査資料 |
| 影響範囲の探索 | {doc}`explore` | 1件の要求・仕様・設計・実装を起点とした上流・下流の追跡 |
| テスト報告書（版別一覧） | {doc}`report` | ベーステスト仕様書 Ver ごとに作成したテスト報告書の一覧と過去版アーカイブ |

:::

::::

## ファイル別の対応概要

::::{dropdown} ファイル別対応表・トレーサビリティ一覧を開く（5ファイル・7実装単位）

```{table}
:class: upstream-list

| ファイル | 実装 ID | 対応設計 | 主な担当 |
|---|---|---|---|
| `tool/main.py` | {need}`IMP_GUI <IMP_GUI>`・{need}`IMP_SESSION <IMP_SESSION>` | {need}`DS_FORM <DS_FORM>`・{need}`DS_RUN <DS_RUN>` | 画面構築・入力・プレビュー、INI パス解決、生成中の操作制限と終了待機 |
| `tool/engine.py` | {need}`IMP_PARSE <IMP_PARSE>`・{need}`IMP_ENGINE <IMP_ENGINE>` | {need}`DS_PARSE <DS_PARSE>`・{need}`DS_RUN <DS_RUN>` | 入力式の解析、スタブ起動・回収、モデル保存、ログ出力 |
| `tool/matlab_stub.py` | {need}`IMP_STUB <IMP_STUB>` | {need}`DS_MODEL <DS_MODEL>` | ブロック・配線の構築と JSON 標準出力 |
| `tool/config.ini` | {need}`IMP_INI <IMP_INI>` | {need}`DS_FORM <DS_FORM>` | 既定の出力先とログの相対パス定義 |
| `tool/run.bat` | {need}`IMP_BAT <IMP_BAT>` | {need}`DS_FORM <DS_FORM>` | Windows 環境での GUI 起動ランチャー |
```

:::{dropdown} 実装単位と設計・テスト・対象外の対応一覧（全7件）

```{needtable}
:style: table
:class: upstream-list
:filter: type == "impl"
:columns: id;title as "実装";implements as "対象設計";verifies_back as "検証するテスト項目";waives_back as "省略・対象外"
```

:::

::::

(impl-form)=
## 入力・画面・起動設定（対象設計: DS_FORM）

::::{dropdown} この領域の実装単位を開く（対象設計: DS_FORM・3件）

対象設計: {need}`DS_FORM <DS_FORM>`。画面操作、Windows 起動ランチャー、既定設定の3単位で構成する。

:::{dropdown} IMP_GUI｜電卓画面と生成操作（tool/main.py）

```{impl} 電卓画面と生成操作
:id: IMP_GUI
:implements: DS_FORM

{download}`tool/main.py <../tool/main.py>`　画面の構築、入力・参照、生成中の操作制御、プレビュー。
```

:::

:::{dropdown} IMP_BAT｜Windows 起動ランチャー（tool/run.bat）

```{impl} Windows 起動ランチャー
:id: IMP_BAT
:implements: DS_FORM

{download}`tool/run.bat <../tool/run.bat>`　スクリプトの配置先を基準に GUI を起動する。
```

:::

:::{dropdown} IMP_INI｜既定の出力先とログ（tool/config.ini）

```{impl} 既定の出力先とログ
:id: IMP_INI
:implements: DS_FORM

{download}`tool/config.ini <../tool/config.ini>`　相対パスは INI のあるフォルダを基準に解決する。
```

:::

::::

(impl-parse)=
## 入力式の解析（対象設計: DS_PARSE）

::::{dropdown} この領域の実装単位を開く（対象設計: DS_PARSE・1件）

対象設計: {need}`DS_PARSE <DS_PARSE>`。式の分解と境界検証を担当する。

:::{dropdown} IMP_PARSE｜入力式の解析（tool/engine.py）

```{impl} 入力式の解析
:id: IMP_PARSE
:implements: DS_PARSE

{download}`tool/engine.py <../tool/engine.py>`　parse_expression が左右の値と演算子を返す。
```

:::

::::

(impl-model)=
## ブロック図モデルの構築（対象設計: DS_MODEL）

::::{dropdown} この領域の実装単位を開く（対象設計: DS_MODEL・1件）

対象設計: {need}`DS_MODEL <DS_MODEL>`。別プロセスで模擬モデル JSON を構築する。

:::{dropdown} IMP_STUB｜MATLAB スタブ（tool/matlab_stub.py）

```{impl} MATLAB スタブ
:id: IMP_STUB
:implements: DS_MODEL

{download}`tool/matlab_stub.py <../tool/matlab_stub.py>`　build_model がブロックと接続を構築し、標準出力に JSON を返す。
```

:::

::::

(impl-run)=
## 生成実行・保存・画面状態制御（対象設計: DS_RUN）

::::{dropdown} この領域の実装単位を開く（対象設計: DS_RUN・2件）

対象設計: {need}`DS_RUN <DS_RUN>`。生成処理エンジンと、起動設定・画面状態制御の2単位で構成する。

:::{dropdown} IMP_ENGINE｜生成と保存の制御（tool/engine.py）

```{impl} 生成と保存の制御
:id: IMP_ENGINE
:implements: DS_RUN

{download}`tool/engine.py <../tool/engine.py>`　generate がプロセスの起動・終了、ファイル保存、ログ出力を担当する。
```

:::

:::{dropdown} IMP_SESSION｜起動設定の解決と画面の状態制御（tool/main.py）

```{impl} 起動設定の解決と画面の状態制御
:id: IMP_SESSION
:implements: DS_RUN

{download}`tool/main.py <../tool/main.py>`　load_config が {download}`INI <../tool/config.ini>` のパスを解決する。App が生成中の操作を制限し、終了要求を処理完了まで保留する。
```

:::

::::
