# 四則演算モデル生成ツールのテスト仕様書

## 対象の概要

::::{dropdown} 対象の概要と上流文書への参照を開く

電卓画面から式と保存先を指定して **モデルを生成** を実行すると、Python 製 MATLAB スタブが定数・演算・出力の各ブロックと配線を組み立て、スタブの終了を確認した後に JSON を保存してプレビューを描画する。

テストの根拠となる上流文書は種類ごとに独立した文書として分離している（要求仕様書 {doc}`requirements`： {need}`REQ_INPUT <REQ_INPUT>`・{need}`REQ_MODEL <REQ_MODEL>`・{need}`REQ_RUN <REQ_RUN>`、仕様書 {doc}`spec`、設計書 {doc}`design`、実装対応表 {doc}`implementation`）。本書は、それらを検証するためのテスト仕様とテスト項目を記載する。

:::{dropdown} 関連文書（別文書）一覧

| 役割 | 文書 | 内容 |
|---|---|---|
| 要求仕様書（上流文書） | {doc}`requirements` | システム全体の要求定義（`REQ_*`） |
| 仕様書（上流文書） | {doc}`spec` | 合否判定可能な振る舞いの仕様定義（`SP_*`）と優先度基準 |
| 設計書（上流文書） | {doc}`design` | 仕様を実現するモジュール構成と単体テスト方針（`DS_*`） |
| 実装対応表（上流文書） | {doc}`implementation` | 設計とソースコード・設定ファイルの対応一覧（`IMP_*`） |
| テスト報告書（版別一覧） | {doc}`report` | ベースとなるテスト仕様書 Ver ごとに作成したテスト報告書の一覧と過去版アーカイブ（各報告書に表紙シート・結果付き項目表・実行結果レコードを記載。テスト仕様書には結果を記載しない） |
| 確認・監査用の参照文書 | {doc}`coverage` | トレーサビリティと網羅性の判定、処置が必要な項目、省略・対象外の記録（{doc}`omissions`）、各種調査資料 |

:::

::::

## 構成と参照手順

:::{dropdown} 構成と参照手順を開く（3ステップと別文書管理）

1. 本書の {ref}`common-settings` と {ref}`expected-notation` で、全項目に共通する前提条件と表記規則を確認する。
2. 機能別のテスト仕様（単体テスト仕様 U1〜U3、外部テスト仕様 E1〜E4）で、観点表と選定理由から対象項目 No. を特定し、直下の項目表で入力・条件と期待値を確認する。
3. 項目 No. のリンク先である {doc}`items` で、前提・手順・合否判定基準の詳細を確認する。

上流文書（{doc}`requirements`・{doc}`spec`・{doc}`design`・{doc}`implementation`）、テスト報告書（{doc}`report`）、網羅性の確認結果（{doc}`coverage`）は、テスト仕様書の章には含めず別文書として管理する。

:::

(common-settings)=
## 共通設定

::::{dropdown} 共通設定を開く（入力式・出力先・既存ファイル・生成操作・応答期限）

項目表で明記しない条件および「—」のセルは共通値に従う。単体テストには対象関数に必要な項目のみ適用する。

:::{dropdown} 共通設定の一覧表

| 項目 | 共通値 | 備考 |
|---|---|---|
| 入力式 | {{ defaults.formula }} | 左辺 8、演算 {{ defaults.operator_name }}、右辺 {{ defaults.right_value }} |
| 出力先 | 一時フォルダ内の `model.json` | 書き込み可能な絶対パス |
| 既存モデル | なし | 「あり」の項目では置換・保持を判別できるファイルを用意する |
| 既存ログ | なし | 「あり」の項目では追記を判別できるファイルを用意する |
| 生成操作 | 1回 | 編集・ファイル選択のみの節では実行しない |
| 応答期限 | 10秒 | タイムアウト試験の短縮値は項目表の前に対象の No. とともに記載する |

:::

::::

(expected-notation)=
## 期待値の表記

::::{dropdown} 期待値の表記を開く（配線・位置・ログ順序・プロセス回収）

項目表および項目詳細で使用する略記の定義を示す。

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

```{toctree}
:maxdepth: 2
:caption: 単体テスト仕様

features/parse
features/blocks
features/engine
```

```{toctree}
:maxdepth: 2
:caption: 外部テスト仕様

features/input
features/model
features/run
features/session
```

```{toctree}
:maxdepth: 2
:caption: テスト項目一覧

items
```
