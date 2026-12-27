# 四則演算モデル生成ツールのテスト仕様

電卓画面から式と保存先を指定して **モデルを生成** を実行すると、Python 製 MATLAB スタブが定数・演算・出力の各ブロックと配線を組み立て、スタブの終了を確認した後に JSON を保存してプレビューを描画する。

## 構成と参照手順

1. {doc}`coverage` で全体の判定と、処置が必要なものを確認する。
2. {doc}`spec` で各仕様 ID の振る舞いと対応設計・実装を確認する。
3. 各機能のテスト仕様（U1〜U3、E1〜E3）で観点表から対象項目 No. を特定し、直下の項目表で入力と期待値を確認する。項目 No. から {doc}`items` の詳細および {doc}`results` へ移動できる。

(common-settings)=
## 共通設定

項目表で明記しない条件および「—」のセルは下表の共通値に従う。単体テストには対象関数に必要な項目のみ適用する。

| 項目 | 共通値 | 備考 |
|---|---|---|
| 入力式 | {{ defaults.formula }} | 左辺 8、演算 {{ defaults.operator_name }}、右辺 {{ defaults.right_value }} |
| 出力先 | 一時フォルダ内の `model.json` | 書き込み可能な絶対パス |
| 既存モデル | なし | 「あり」の項目では置換・保持を判別できるファイルを用意する |
| 既存ログ | なし | 「あり」の項目では追記を判別できるファイルを用意する |
| 生成操作 | 1回 | 編集・ファイル選択のみの節では実行しない |
| 応答期限 | 10秒 | タイムアウト試験のみ短縮値を項目表直下に記載する |

(expected-notation)=
## 期待値の表記

| 表記 | 内容 |
|---|---|
| 規定の3本 | 定数 A → OP 第1端子、定数 B → OP 第2端子、OP → 出力 Y |
| 規定位置 | A `(40,40)`、B `(40,140)`、OP `(200,90)`、Y `(360,90)` |
| ログ: 正常 | `start → generated → close → saved` |
| ログ: 追記・正常 | 既存ログの末尾に正常順序を追記 |
| ログ: 異常 | `start → close → error` |
| ログ: 入力拒否 | `error` のみ |
| 回収済み | 子プロセスが終了し、親が終了状態を取得済み |

```{toctree}
:maxdepth: 2

coverage
spec
features/parse
features/blocks
features/engine
features/input
features/model
features/run
items
results
```
