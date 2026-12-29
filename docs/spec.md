---
orphan: true
---

# 四則演算モデル生成ツールの仕様書

::::{dropdown} 本書の概要・章構成・優先度基準・関連文書を開く

本書は、要求仕様書（{doc}`requirements`）の各要求を合否判定可能な振る舞いへと具体化した仕様（`SP_*`・全37件）を定義する独立した仕様書である。設計は {doc}`design`、ソースコードとの対応は {doc}`implementation`、検証するテスト項目は {doc}`index` および各仕様カード内のリンクから辿れる。

:::{dropdown} 章の構成（全37件）

```{table}
:class: upstream-list

| 章 | 対象要求 | 件数 | 扱う範囲 |
|---|---|---|---|
| {ref}`spec-input` | {need}`REQ_INPUT <REQ_INPUT>` | 9件 | 電卓画面での式入力・編集・保存先選択と、入力式の分解・検証 |
| {ref}`spec-model` | {need}`REQ_MODEL <REQ_MODEL>` | 8件 | 四則演算ブロック・定数・配線・配置の構築と画面プレビュー |
| {ref}`spec-run` | {need}`REQ_RUN <REQ_RUN>` | 20件 | スタブの別プロセス起動・重複防止・終了確認・JSON 保存・異常時保護・ログ記録 |
```

:::

:::{dropdown} 仕様の粒度と優先度（priority）の基準

- **仕様の粒度**: 1つの仕様 ID（`SP_*`）に、合否を個別に判定できる振る舞いを1つ記載する。
- **他文書との対応**: 各仕様カード内のリンクから、上流の要求（{doc}`requirements`）、下流の設計（{doc}`design`）、および「検証するテスト項目」（{doc}`items`）へ直接辿れる。

`priority` は、その仕様が満たされないときの影響で決める。以下の基準を 2026-12-29 に正式採用した。

```{table}
:class: coverage-table priority-list

| 優先度 | 基準 |
|---|---|
| 高（high） | 既存のデータを失う、または誤ったモデルを正しい結果として保存する |
| 中（medium） | 不正な入力や異常を適切に扱えない、保存先を取り違える、処理の経過を追えない |
| 低（low） | 画面の表示や編集操作の誤りで、利用者がその場で気づいてやり直せる |
```

:::

:::{dropdown} 関連文書（別文書）

| 役割 | 文書 | 内容 |
|---|---|---|
| 要求仕様書 | {doc}`requirements` | 本書の仕様の上流となる要求定義（`REQ_*`） |
| 設計書 | {doc}`design` | 本書の仕様を実現するモジュール構成と単体テスト方針（`DS_*`） |
| 実装対応表 | {doc}`implementation` | 設計とソースコード・設定ファイルの対応一覧（`IMP_*`） |
| テスト仕様書 | {doc}`index` | 本書の仕様を検証する機能別テスト仕様とテスト項目一覧（{doc}`items`） |
| 確認・監査用の参照文書 | {doc}`coverage` | トレーサビリティと網羅性の判定、省略・対象外の記録（{doc}`omissions`）、各種調査資料 |
| 影響範囲の探索 | {doc}`explore` | 1件の要求・仕様・設計・実装を起点とした上流・下流の追跡 |
| テスト報告書（版別一覧） | {doc}`report` | ベーステスト仕様書 Ver ごとに作成したテスト報告書の一覧と過去版アーカイブ |

:::

::::

(spec-input)=
## 電卓画面で式と保存先を指定し、誤入力を修正できる

:::::{dropdown} この章の仕様を開く（対象要求: REQ_INPUT・全9件）

対象要求: {need}`REQ_INPUT <REQ_INPUT>`。キー入力・編集・保存先選択（6件）と、起動前の式検証（3件）を定義する。

:::{dropdown} この章の仕様と設計・テスト項目の対応一覧（9件）

```{needtable}
:style: table
:class: upstream-list
:filter: type == "spec" and "REQ_INPUT" in specifies
:columns: id;title as "仕様";priority as "優先度";designs_back as "対応設計";verifies_back as "検証するテスト項目"
```

:::

::::{dropdown} 電卓画面の入力・編集とファイル参照（6件）

:::{dropdown} SP_DIGIT［低］数字キーを押すと、押した数字が式の末尾に加わる

```{spec} 数字キーを押すと、押した数字が式の末尾に加わる
:id: SP_DIGIT
:priority: low
:specifies: REQ_INPUT
```

:::

:::{dropdown} SP_OPERATOR［低］四則演算キーは式に対応する半角記号（+、-、*、/）を追加する

```{spec} 四則演算キーは式に対応する半角記号（+、-、*、/）を追加する
:id: SP_OPERATOR
:priority: low
:specifies: REQ_INPUT
```

:::

:::{dropdown} SP_BACK［低］1字削除で式の末尾だけを取り除く

```{spec} 1字削除で式の末尾だけを取り除く
:id: SP_BACK
:priority: low
:specifies: REQ_INPUT
```

:::

:::{dropdown} SP_CLEAR［低］クリアで式全体を空にする

```{spec} クリアで式全体を空にする
:id: SP_CLEAR
:priority: low
:specifies: REQ_INPUT
```

:::

:::{dropdown} SP_PICK［中］参照で確定したファイルのパスが出力先欄に入る

```{spec} 参照で確定したファイルのパスが出力先欄に入る
:id: SP_PICK
:priority: medium
:specifies: REQ_INPUT
```

:::

:::{dropdown} SP_CANCEL［中］参照をキャンセルすると元のパスを維持する

```{spec} 参照をキャンセルすると元のパスを維持する
:id: SP_CANCEL
:priority: medium
:specifies: REQ_INPUT
```

:::

::::

::::{dropdown} 入力式の分解・検証（3件）

:::{dropdown} SP_SYNTAX［中］2つの整数と演算子1個の形でない式は起動前に InvalidExpression で拒否する

```{spec} 2つの整数と演算子1個の形でない式は起動前に InvalidExpression で拒否する
:id: SP_SYNTAX
:priority: medium
:specifies: REQ_INPUT
```

:::

:::{dropdown} SP_LIMIT［中］片方でも5桁以上なら起動前に InvalidExpression で拒否する

```{spec} 片方でも5桁以上なら起動前に InvalidExpression で拒否する
:id: SP_LIMIT
:priority: medium
:specifies: REQ_INPUT
```

:::

:::{dropdown} SP_ZERO［中］除数が0なら起動前に DivisionByZero で拒否する

```{spec} 除数が0なら起動前に DivisionByZero で拒否する
:id: SP_ZERO
:priority: medium
:specifies: REQ_INPUT
```

:::

::::

:::::

(spec-model)=
## 入力した四則演算をブロック図として保存・確認できる

::::{dropdown} この章の仕様を開く（対象要求: REQ_MODEL・全8件）

対象要求: {need}`REQ_MODEL <REQ_MODEL>`。演算ブロック種別、定数、配線、配置座標、および画面プレビュー（8件）を定義する。

:::{dropdown} この章の仕様と設計・テスト項目の対応一覧（8件）

```{needtable}
:style: table
:class: upstream-list
:filter: type == "spec" and "REQ_MODEL" in specifies
:columns: id;title as "仕様";priority as "優先度";designs_back as "対応設計";verifies_back as "検証するテスト項目"
```

:::

:::{dropdown} SP_ADD［高］加算なら OP に Add を置く

```{spec} 加算なら OP に Add を置く
:id: SP_ADD
:priority: high
:specifies: REQ_MODEL
```

:::

:::{dropdown} SP_SUB［高］減算なら OP に Subtract を置く

```{spec} 減算なら OP に Subtract を置く
:id: SP_SUB
:priority: high
:specifies: REQ_MODEL
```

:::

:::{dropdown} SP_MUL［高］乗算なら OP に Multiply を置く

```{spec} 乗算なら OP に Multiply を置く
:id: SP_MUL
:priority: high
:specifies: REQ_MODEL
```

:::

:::{dropdown} SP_DIV［高］除算なら OP に Divide を置く

```{spec} 除算なら OP に Divide を置く
:id: SP_DIV
:priority: high
:specifies: REQ_MODEL
```

:::

:::{dropdown} SP_CONSTANT［高］左右の入力値をそれぞれ定数ブロック A、B に設定する

```{spec} 左右の入力値をそれぞれ定数ブロック A、B に設定する
:id: SP_CONSTANT
:priority: high
:specifies: REQ_MODEL
```

:::

:::{dropdown} SP_WIRE［高］A を OP の端子1、B を端子2、OP の出力を Outport の Y に接続する

```{spec} A を OP の端子1、B を端子2、OP の出力を Outport の Y に接続する
:id: SP_WIRE
:priority: high
:specifies: REQ_MODEL
```

:::

:::{dropdown} SP_LAYOUT［低］A、B、OP、Y の位置を順に (40,40)、(40,140)、(200,90)、(360,90) とする

```{spec} A、B、OP、Y の位置を順に (40,40)、(40,140)、(200,90)、(360,90) とする
:id: SP_LAYOUT
:priority: low
:specifies: REQ_MODEL
```

:::

:::{dropdown} SP_PREVIEW［低］保存成功後、生成した演算ブロックを画面に表示する

```{spec} 保存成功後、生成した演算ブロックを画面に表示する
:id: SP_PREVIEW
:priority: low
:specifies: REQ_MODEL
```

:::

::::

(spec-run)=
## 生成を指示し、処理の終了と保存の成否を後から確認できる

:::::{dropdown} この章の仕様を開く（対象要求: REQ_RUN・全20件）

対象要求: {need}`REQ_RUN <REQ_RUN>`。プロセス起動・重複防止・保存・パス検証・異常保護・ログ記録・起動設定（20件）を定義する。

:::{dropdown} この章の仕様と設計・テスト項目の対応一覧（20件）

```{needtable}
:style: table
:class: upstream-list
:filter: type == "spec" and "REQ_RUN" in specifies
:columns: id;title as "仕様";priority as "優先度";designs_back as "対応設計";verifies_back as "検証するテスト項目"
```

:::

::::{dropdown} 生成実行・保存・完了通知（6件）

:::{dropdown} SP_START［中］有効な式とパスで生成を押すと MATLAB スタブを別プロセスで1回起動する

```{spec} 有効な式とパスで生成を押すと MATLAB スタブを別プロセスで1回起動する
:id: SP_START
:priority: medium
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_BUSY［中］処理中は生成ボタンを無効にして重複起動を防ぐ

```{spec} 処理中は生成ボタンを無効にして重複起動を防ぐ
:id: SP_BUSY
:priority: medium
:specifies: REQ_RUN

生成中は数字・演算・編集・参照を含む全ボタンと出力先パス欄を無効にする。画面を閉じずに処理を終えた場合は再び操作できる状態に戻す。
```

:::

:::{dropdown} SP_CLOSE［中］正常応答後は起動したプロセスの終了を確認してから保存する

```{spec} 正常応答後は起動したプロセスの終了を確認してから保存する
:id: SP_CLOSE
:priority: medium
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_SAVE［高］指定した絶対パスにモデルを UTF-8 の JSON として保存する

```{spec} 指定した絶対パスにモデルを UTF-8 の JSON として保存する
:id: SP_SAVE
:priority: high
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_REPLACE［高］保存に成功したら既存モデルを新しいモデルで全置換する

```{spec} 保存に成功したら既存モデルを新しいモデルで全置換する
:id: SP_REPLACE
:priority: high
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_COMPLETE［低］保存成功後、画面に「生成完了」を表示する

```{spec} 保存成功後、画面に「生成完了」を表示する
:id: SP_COMPLETE
:priority: low
:specifies: REQ_RUN
```

:::

::::

::::{dropdown} 出力先パスの検証（3件）

:::{dropdown} SP_ABSOLUTE［中］相対パスを指定すると起動前に InvalidPath で拒否する

```{spec} 相対パスを指定すると起動前に InvalidPath で拒否する
:id: SP_ABSOLUTE
:priority: medium
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_SUFFIX［中］拡張子が .json 以外なら起動前に InvalidPath で拒否する（大文字小文字は区別しない）

```{spec} 拡張子が .json 以外なら起動前に InvalidPath で拒否する（大文字小文字は区別しない）
:id: SP_SUFFIX
:priority: medium
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_FOLDER［中］親フォルダがない場合は起動前に InvalidPath で拒否する

```{spec} 親フォルダがない場合は起動前に InvalidPath で拒否する
:id: SP_FOLDER
:priority: medium
:specifies: REQ_RUN
```

:::

::::

::::{dropdown} 異常応答・タイムアウト時の保護（3件）

:::{dropdown} SP_RESPONSE［高］スタブの出力がモデルの契約と異なる場合は StubError を表示する

```{spec} スタブの出力がモデルの契約と異なる場合は StubError を表示する
:id: SP_RESPONSE
:priority: high
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_TIMEOUT［中］応答期限を超えたスタブを強制終了して回収する

```{spec} 応答期限を超えたスタブを強制終了して回収する
:id: SP_TIMEOUT
:priority: medium
:specifies: REQ_RUN

画面に Timeout を表示し、応答期限を超えたことを通知する。
```

:::

:::{dropdown} SP_PRESERVE［高］スタブの異常時は既存モデルのバイト列を保持する

```{spec} スタブの異常時は既存モデルのバイト列を保持する
:id: SP_PRESERVE
:priority: high
:specifies: REQ_RUN
```

:::

::::

::::{dropdown} ログ記録（3件）

:::{dropdown} SP_LOG［中］成功時のログに start、generated、close、saved の順で記録する

```{spec} 成功時のログに start、generated、close、saved の順で記録する
:id: SP_LOG
:priority: medium
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_APPEND［高］再生成時は前回までのログを残して末尾に追加する

```{spec} 再生成時は前回までのログを残して末尾に追加する
:id: SP_APPEND
:priority: high
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_ERROR_LOG［中］失敗時はログの末尾に error と理由コードを記録する

```{spec} 失敗時はログの末尾に error と理由コードを記録する
:id: SP_ERROR_LOG
:priority: medium
:specifies: REQ_RUN

ログを開けない場合と、ログがモデルの出力先と同一ファイルの場合は記録しない。
```

:::

::::

::::{dropdown} 保存失敗・競合・応答期限・終了待機・起動設定（5件）

:::{dropdown} SP_SAVE_ERROR［高］モデルの置換に失敗したときは既存のバイト列を保持し、SaveError を表示する

```{spec} モデルの置換に失敗したときは既存のバイト列を保持し、SaveError を表示する
:id: SP_SAVE_ERROR
:priority: high
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_CONFLICT［高］モデルとログが同一ファイルを指す場合は起動前に InvalidPath で拒否し、ファイルを変更しない

```{spec} モデルとログが同一ファイルを指す場合は起動前に InvalidPath で拒否し、ファイルを変更しない
:id: SP_CONFLICT
:priority: high
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_DEADLINE［中］スタブへの応答待ちには標準で10秒の期限を設定する

```{spec} スタブへの応答待ちには標準で10秒の期限を設定する
:id: SP_DEADLINE
:priority: medium
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_WAIT_CLOSE［中］生成中の終了要求には「生成処理の終了を待っています。」と表示し、処理完了後に画面を閉じる

```{spec} 生成中の終了要求には「生成処理の終了を待っています。」と表示し、処理完了後に画面を閉じる
:id: SP_WAIT_CLOSE
:priority: medium
:specifies: REQ_RUN
```

:::

:::{dropdown} SP_INI［中］INI で指定したモデルとログの相対パスは INI のあるフォルダを基準に解決する

```{spec} INI で指定したモデルとログの相対パスは INI のあるフォルダを基準に解決する
:id: SP_INI
:priority: medium
:specifies: REQ_RUN
```

:::

::::

:::::
