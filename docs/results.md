---
orphan: true
---

# テスト実行結果

::::{dropdown} 実行結果の概要・環境・一覧表を開く（合格 57件 / 不合格 0件 / 実行エラー 0件 / 未実施 0件）

本資料は、テスト仕様書（{doc}`index`）に記載したテスト項目の実行結果を記録する独立した文書である。上流文書は要求仕様書（{doc}`requirements`）・仕様書（{doc}`spec`）・設計書（{doc}`design`）・実装対応表（{doc}`implementation`）、全体の網羅性判定は {doc}`coverage` を参照する。

**合格 57件** / **不合格 0件** / **実行エラー 0件** / **未実施 0件**

実行環境は `Linux-Python3.11.15-Tk-MATLAB-stub`、実行回は `20261229T023927.153776Z`（UTC）である。
ツール版は `67c323a906d9`、仕様版は `ee3cdc936a1c` である。

:::{dropdown} 実行前提と版情報の算出方法

外部テストは Tk の画面を起動し、ボタンと入力欄を操作する。ファイル選択では OS のダイアログの戻り値を指定する。モデル生成には別プロセスの Python 製 MATLAB スタブを使う。実際の MATLAB、Simulink、Windows バッチは今回の実行対象外である。

`python tests/record_results.py` が実行した unittest の結果である。ツール版はツール一式、仕様版は仕様原稿とテストコードの内容から算出する。

:::

:::{dropdown} テスト実行結果の一覧表（全57件）

```{needtable}
:filter: type in ("unit_result", "external_result")
:columns: id;records as "項目";type_name as "種別";verdict as "判定"
```

:::

::::

## 単体テスト結果

::::{dropdown} 単体テスト結果の詳細（18件・すべて合格）

:::{dropdown} 合格｜U3-06（UR_ALIAS → TC_ALIAS）出力とログが同一

```{unit_result} 合格 · TC_ALIAS
:id: UR_ALIAS
:records: TC_ALIAS
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U3-06　出力とログが同一

実行記録　`UnitTests.test_TC_ALIAS` → **passed**
```

:::

:::{dropdown} 合格｜U3-02（UR_BAD_JSON → TC_BAD_JSON）不正JSON

```{unit_result} 合格 · TC_BAD_JSON
:id: UR_BAD_JSON
:records: TC_BAD_JSON
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U3-02　不正JSON

実行記録　`UnitTests.test_TC_BAD_JSON` → **passed**
```

:::

:::{dropdown} 合格｜U3-03（UR_BAD_MODEL → TC_BAD_MODEL）ブロック欠落

```{unit_result} 合格 · TC_BAD_MODEL
:id: UR_BAD_MODEL
:records: TC_BAD_MODEL
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U3-03　ブロック欠落

実行記録　`UnitTests.test_TC_BAD_MODEL` → **passed**
```

:::

:::{dropdown} 合格｜U2-01（UR_BLOCK_ADD → TC_BLOCK_ADD）加算の構築

```{unit_result} 合格 · TC_BLOCK_ADD
:id: UR_BLOCK_ADD
:records: TC_BLOCK_ADD
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U2-01　加算の構築

実行記録　`UnitTests.test_TC_BLOCK_ADD` → **passed**
```

:::

:::{dropdown} 合格｜U2-04（UR_BLOCK_DIVIDE → TC_BLOCK_DIVIDE）除算の構築

```{unit_result} 合格 · TC_BLOCK_DIVIDE
:id: UR_BLOCK_DIVIDE
:records: TC_BLOCK_DIVIDE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U2-04　除算の構築

実行記録　`UnitTests.test_TC_BLOCK_DIVIDE` → **passed**
```

:::

:::{dropdown} 合格｜U2-03（UR_BLOCK_MULTIPLY → TC_BLOCK_MULTIPLY）乗算の構築

```{unit_result} 合格 · TC_BLOCK_MULTIPLY
:id: UR_BLOCK_MULTIPLY
:records: TC_BLOCK_MULTIPLY
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U2-03　乗算の構築

実行記録　`UnitTests.test_TC_BLOCK_MULTIPLY` → **passed**
```

:::

:::{dropdown} 合格｜U2-02（UR_BLOCK_SUBTRACT → TC_BLOCK_SUBTRACT）減算の構築

```{unit_result} 合格 · TC_BLOCK_SUBTRACT
:id: UR_BLOCK_SUBTRACT
:records: TC_BLOCK_SUBTRACT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U2-02　減算の構築

実行記録　`UnitTests.test_TC_BLOCK_SUBTRACT` → **passed**
```

:::

:::{dropdown} 合格｜U1-07（UR_DECIMAL → TC_DECIMAL）小数を拒否

```{unit_result} 合格 · TC_DECIMAL
:id: UR_DECIMAL
:records: TC_DECIMAL
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U1-07　小数を拒否

実行記録　`UnitTests.test_TC_DECIMAL` → **passed**
```

:::

:::{dropdown} 合格｜U3-01（UR_EXIT → TC_EXIT）異常終了

```{unit_result} 合格 · TC_EXIT
:id: UR_EXIT
:records: TC_EXIT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U3-01　異常終了

実行記録　`UnitTests.test_TC_EXIT` → **passed**
```

:::

:::{dropdown} 合格｜U1-08（UR_EXTRA → TC_EXTRA）演算子が複数

```{unit_result} 合格 · TC_EXTRA
:id: UR_EXTRA
:records: TC_EXTRA
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U1-08　演算子が複数

実行記録　`UnitTests.test_TC_EXTRA` → **passed**
```

:::

:::{dropdown} 合格｜U3-05（UR_LOG_ERROR → TC_LOG_ERROR）ログ先がディレクトリ

```{unit_result} 合格 · TC_LOG_ERROR
:id: UR_LOG_ERROR
:records: TC_LOG_ERROR
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U3-05　ログ先がディレクトリ

実行記録　`UnitTests.test_TC_LOG_ERROR` → **passed**
```

:::

:::{dropdown} 合格｜U1-04（UR_LONG → TC_LONG）左辺が5桁

```{unit_result} 合格 · TC_LONG
:id: UR_LONG
:records: TC_LONG
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U1-04　左辺が5桁

実行記録　`UnitTests.test_TC_LONG` → **passed**
```

:::

:::{dropdown} 合格｜U1-05（UR_LONG_RIGHT → TC_LONG_RIGHT）右辺が5桁

```{unit_result} 合格 · TC_LONG_RIGHT
:id: UR_LONG_RIGHT
:records: TC_LONG_RIGHT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U1-05　右辺が5桁

実行記録　`UnitTests.test_TC_LONG_RIGHT` → **passed**
```

:::

:::{dropdown} 合格｜U1-02（UR_MAX → TC_MAX）両辺が上限

```{unit_result} 合格 · TC_MAX
:id: UR_MAX
:records: TC_MAX
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U1-02　両辺が上限

実行記録　`UnitTests.test_TC_MAX` → **passed**
```

:::

:::{dropdown} 合格｜U1-01（UR_MIN → TC_MIN）最小の整数

```{unit_result} 合格 · TC_MIN
:id: UR_MIN
:records: TC_MIN
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U1-01　最小の整数

実行記録　`UnitTests.test_TC_MIN` → **passed**
```

:::

:::{dropdown} 合格｜U1-03（UR_PAD → TC_PAD）先頭ゼロを十進数で解釈

```{unit_result} 合格 · TC_PAD
:id: UR_PAD
:records: TC_PAD
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U1-03　先頭ゼロを十進数で解釈

実行記録　`UnitTests.test_TC_PAD` → **passed**
```

:::

:::{dropdown} 合格｜U3-04（UR_SAVE_ERROR → TC_SAVE_ERROR）置換拒否

```{unit_result} 合格 · TC_SAVE_ERROR
:id: UR_SAVE_ERROR
:records: TC_SAVE_ERROR
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U3-04　置換拒否

実行記録　`UnitTests.test_TC_SAVE_ERROR` → **passed**
```

:::

:::{dropdown} 合格｜U1-06（UR_ZERO → TC_ZERO）先頭ゼロを含むゼロ除算

```{unit_result} 合格 · TC_ZERO
:id: UR_ZERO
:records: TC_ZERO
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　U1-06　先頭ゼロを含むゼロ除算

実行記録　`UnitTests.test_TC_ZERO` → **passed**
```

:::

::::

## 外部テスト結果

::::{dropdown} 外部テスト結果の詳細（39件・すべて合格）

:::{dropdown} 合格｜E2-01（ER_ADD → TC_ADD）加算モデルの生成

```{external_result} 合格 · TC_ADD
:id: ER_ADD
:records: TC_ADD
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E2-01　加算モデルの生成

実行記録　`ExternalTests.test_TC_ADD` → **passed**
```

:::

:::{dropdown} 合格｜E1-03（ER_BACK → TC_BACK）末尾だけ削除

```{external_result} 合格 · TC_BACK
:id: ER_BACK
:records: TC_BACK
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-03　末尾だけ削除

実行記録　`ExternalTests.test_TC_BACK` → **passed**
```

:::

:::{dropdown} 合格｜E1-15（ER_BACK_EMPTY → TC_BACK_EMPTY）空の式表示で削除

```{external_result} 合格 · TC_BACK_EMPTY
:id: ER_BACK_EMPTY
:records: TC_BACK_EMPTY
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-15　空の式表示で削除

実行記録　`ExternalTests.test_TC_BACK_EMPTY` → **passed**
```

:::

:::{dropdown} 合格｜E1-16（ER_BACK_ONE → TC_BACK_ONE）1文字の式表示で削除

```{external_result} 合格 · TC_BACK_ONE
:id: ER_BACK_ONE
:records: TC_BACK_ONE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-16　1文字の式表示で削除

実行記録　`ExternalTests.test_TC_BACK_ONE` → **passed**
```

:::

:::{dropdown} 合格｜E1-17（ER_BACK_REPEAT → TC_BACK_REPEAT）複数文字の式表示で連続削除

```{external_result} 合格 · TC_BACK_REPEAT
:id: ER_BACK_REPEAT
:records: TC_BACK_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-17　複数文字の式表示で連続削除

実行記録　`ExternalTests.test_TC_BACK_REPEAT` → **passed**
```

:::

:::{dropdown} 合格｜E1-06（ER_CANCEL → TC_CANCEL）キャンセル

```{external_result} 合格 · TC_CANCEL
:id: ER_CANCEL
:records: TC_CANCEL
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-06　キャンセル

実行記録　`ExternalTests.test_TC_CANCEL` → **passed**
```

:::

:::{dropdown} 合格｜E1-04（ER_CLEAR → TC_CLEAR）全体を消去

```{external_result} 合格 · TC_CLEAR
:id: ER_CLEAR
:records: TC_CLEAR
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-04　全体を消去

実行記録　`ExternalTests.test_TC_CLEAR` → **passed**
```

:::

:::{dropdown} 合格｜E1-18（ER_CLEAR_EMPTY → TC_CLEAR_EMPTY）空の式表示でクリア

```{external_result} 合格 · TC_CLEAR_EMPTY
:id: ER_CLEAR_EMPTY
:records: TC_CLEAR_EMPTY
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-18　空の式表示でクリア

実行記録　`ExternalTests.test_TC_CLEAR_EMPTY` → **passed**
```

:::

:::{dropdown} 合格｜E1-19（ER_CLEAR_ONE → TC_CLEAR_ONE）1文字の式表示でクリア

```{external_result} 合格 · TC_CLEAR_ONE
:id: ER_CLEAR_ONE
:records: TC_CLEAR_ONE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-19　1文字の式表示でクリア

実行記録　`ExternalTests.test_TC_CLEAR_ONE` → **passed**
```

:::

:::{dropdown} 合格｜E1-20（ER_CLEAR_REPEAT → TC_CLEAR_REPEAT）複数文字の式表示で連続クリア

```{external_result} 合格 · TC_CLEAR_REPEAT
:id: ER_CLEAR_REPEAT
:records: TC_CLEAR_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-20　複数文字の式表示で連続クリア

実行記録　`ExternalTests.test_TC_CLEAR_REPEAT` → **passed**
```

:::

:::{dropdown} 合格｜E4-02（ER_CLOSE_WAIT → TC_CLOSE_WAIT）生成中の終了要求と保存完了待ち

```{external_result} 合格 · TC_CLOSE_WAIT
:id: ER_CLOSE_WAIT
:records: TC_CLOSE_WAIT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E4-02　生成中の終了要求と保存完了待ち

実行記録　`ExternalTests.test_TC_CLOSE_WAIT` → **passed**
```

:::

:::{dropdown} 合格｜E1-01（ER_DIGIT → TC_DIGIT）数字を順に追記

```{external_result} 合格 · TC_DIGIT
:id: ER_DIGIT
:records: TC_DIGIT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-01　数字を順に追記

実行記録　`ExternalTests.test_TC_DIGIT` → **passed**
```

:::

:::{dropdown} 合格｜E1-08（ER_DIGITS → TC_DIGITS）上限を超える桁数

```{external_result} 合格 · TC_DIGITS
:id: ER_DIGITS
:records: TC_DIGITS
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-08　上限を超える桁数

実行記録　`ExternalTests.test_TC_DIGITS` → **passed**
```

:::

:::{dropdown} 合格｜E1-10（ER_DIGIT_ONE → TC_DIGIT_ONE）数字を1回入力

```{external_result} 合格 · TC_DIGIT_ONE
:id: ER_DIGIT_ONE
:records: TC_DIGIT_ONE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-10　数字を1回入力

実行記録　`ExternalTests.test_TC_DIGIT_ONE` → **passed**
```

:::

:::{dropdown} 合格｜E1-11（ER_DIGIT_REPEAT → TC_DIGIT_REPEAT）同じ数字を連続入力

```{external_result} 合格 · TC_DIGIT_REPEAT
:id: ER_DIGIT_REPEAT
:records: TC_DIGIT_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-11　同じ数字を連続入力

実行記録　`ExternalTests.test_TC_DIGIT_REPEAT` → **passed**
```

:::

:::{dropdown} 合格｜E2-04（ER_DIV → TC_DIV）除算モデルの生成

```{external_result} 合格 · TC_DIV
:id: ER_DIV
:records: TC_DIV
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E2-04　除算モデルの生成

実行記録　`ExternalTests.test_TC_DIV` → **passed**
```

:::

:::{dropdown} 合格｜E2-05（ER_DIV_ONE → TC_DIV_ONE）除算モデルの生成（除数1）

```{external_result} 合格 · TC_DIV_ONE
:id: ER_DIV_ONE
:records: TC_DIV_ONE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E2-05　除算モデルの生成（除数1）

実行記録　`ExternalTests.test_TC_DIV_ONE` → **passed**
```

:::

:::{dropdown} 合格｜E1-09（ER_DIV_ZERO → TC_DIV_ZERO）除数がゼロ

```{external_result} 合格 · TC_DIV_ZERO
:id: ER_DIV_ZERO
:records: TC_DIV_ZERO
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-09　除数がゼロ

実行記録　`ExternalTests.test_TC_DIV_ZERO` → **passed**
```

:::

:::{dropdown} 合格｜E3-08（ER_EXTENSION → TC_EXTENSION）拡張子.txt

```{external_result} 合格 · TC_EXTENSION
:id: ER_EXTENSION
:records: TC_EXTENSION
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-08　拡張子.txt

実行記録　`ExternalTests.test_TC_EXTENSION` → **passed**
```

:::

:::{dropdown} 合格｜E1-07（ER_INCOMPLETE → TC_INCOMPLETE）右辺なし

```{external_result} 合格 · TC_INCOMPLETE
:id: ER_INCOMPLETE
:records: TC_INCOMPLETE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-07　右辺なし

実行記録　`ExternalTests.test_TC_INCOMPLETE` → **passed**
```

:::

:::{dropdown} 合格｜E2-03（ER_MUL → TC_MUL）乗算モデルの生成

```{external_result} 合格 · TC_MUL
:id: ER_MUL
:records: TC_MUL
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E2-03　乗算モデルの生成

実行記録　`ExternalTests.test_TC_MUL` → **passed**
```

:::

:::{dropdown} 合格｜E3-03（ER_NEW_LOG → TC_NEW_LOG）既存モデルを置換して新規記録

```{external_result} 合格 · TC_NEW_LOG
:id: ER_NEW_LOG
:records: TC_NEW_LOG
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-03　既存モデルを置換して新規記録

実行記録　`ExternalTests.test_TC_NEW_LOG` → **passed**
```

:::

:::{dropdown} 合格｜E3-09（ER_NO_DIR → TC_NO_DIR）親なし

```{external_result} 合格 · TC_NO_DIR
:id: ER_NO_DIR
:records: TC_NO_DIR
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-09　親なし

実行記録　`ExternalTests.test_TC_NO_DIR` → **passed**
```

:::

:::{dropdown} 合格｜E1-02（ER_OPERATOR → TC_OPERATOR）加算キーと内部記号

```{external_result} 合格 · TC_OPERATOR
:id: ER_OPERATOR
:records: TC_OPERATOR
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-02　加算キーと内部記号

実行記録　`ExternalTests.test_TC_OPERATOR` → **passed**
```

:::

:::{dropdown} 合格｜E1-14（ER_OP_DIVIDE → TC_OP_DIVIDE）除算キーと内部記号

```{external_result} 合格 · TC_OP_DIVIDE
:id: ER_OP_DIVIDE
:records: TC_OP_DIVIDE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-14　除算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_DIVIDE` → **passed**
```

:::

:::{dropdown} 合格｜E1-12（ER_OP_MINUS → TC_OP_MINUS）減算キーと内部記号

```{external_result} 合格 · TC_OP_MINUS
:id: ER_OP_MINUS
:records: TC_OP_MINUS
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-12　減算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_MINUS` → **passed**
```

:::

:::{dropdown} 合格｜E1-13（ER_OP_MULTIPLY → TC_OP_MULTIPLY）乗算キーと内部記号

```{external_result} 合格 · TC_OP_MULTIPLY
:id: ER_OP_MULTIPLY
:records: TC_OP_MULTIPLY
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-13　乗算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_MULTIPLY` → **passed**
```

:::

:::{dropdown} 合格｜E3-02（ER_OVERWRITE → TC_OVERWRITE）既存モデルを置換して追記

```{external_result} 合格 · TC_OVERWRITE
:id: ER_OVERWRITE
:records: TC_OVERWRITE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-02　既存モデルを置換して追記

実行記録　`ExternalTests.test_TC_OVERWRITE` → **passed**
```

:::

:::{dropdown} 合格｜E1-05（ER_PICK → TC_PICK）別名を選択

```{external_result} 合格 · TC_PICK
:id: ER_PICK
:records: TC_PICK
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E1-05　別名を選択

実行記録　`ExternalTests.test_TC_PICK` → **passed**
```

:::

:::{dropdown} 合格｜E3-05（ER_PROTECT → TC_PROTECT）ブロック欠落・既存モデルあり

```{external_result} 合格 · TC_PROTECT
:id: ER_PROTECT
:records: TC_PROTECT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-05　ブロック欠落・既存モデルあり

実行記録　`ExternalTests.test_TC_PROTECT` → **passed**
```

:::

:::{dropdown} 合格｜E3-07（ER_RELATIVE → TC_RELATIVE）相対パス

```{external_result} 合格 · TC_RELATIVE
:id: ER_RELATIVE
:records: TC_RELATIVE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-07　相対パス

実行記録　`ExternalTests.test_TC_RELATIVE` → **passed**
```

:::

:::{dropdown} 合格｜E3-04（ER_RESPONSE → TC_RESPONSE）ブロック欠落・既存モデルなし

```{external_result} 合格 · TC_RESPONSE
:id: ER_RESPONSE
:records: TC_RESPONSE
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-04　ブロック欠落・既存モデルなし

実行記録　`ExternalTests.test_TC_RESPONSE` → **passed**
```

:::

:::{dropdown} 合格｜E4-01（ER_RETRY → TC_RETRY）生成中の再操作と完了後の復帰

```{external_result} 合格 · TC_RETRY
:id: ER_RETRY
:records: TC_RETRY
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E4-01　生成中の再操作と完了後の復帰

実行記録　`ExternalTests.test_TC_RETRY` → **passed**
```

:::

:::{dropdown} 合格｜E3-12（ER_SAME_PATH → TC_SAME_PATH）モデルとログのパスが競合

```{external_result} 合格 · TC_SAME_PATH
:id: ER_SAME_PATH
:records: TC_SAME_PATH
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-12　モデルとログのパスが競合

実行記録　`ExternalTests.test_TC_SAME_PATH` → **passed**
```

:::

:::{dropdown} 合格｜E3-11（ER_SAVE_FAIL → TC_SAVE_FAIL）既存モデルの置換に失敗

```{external_result} 合格 · TC_SAVE_FAIL
:id: ER_SAVE_FAIL
:records: TC_SAVE_FAIL
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-11　既存モデルの置換に失敗

実行記録　`ExternalTests.test_TC_SAVE_FAIL` → **passed**
```

:::

:::{dropdown} 合格｜E3-01（ER_START → TC_START）生成と終了を確認

```{external_result} 合格 · TC_START
:id: ER_START
:records: TC_START
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-01　生成と終了を確認

実行記録　`ExternalTests.test_TC_START` → **passed**
```

:::

:::{dropdown} 合格｜E2-02（ER_SUB → TC_SUB）減算モデルの生成

```{external_result} 合格 · TC_SUB
:id: ER_SUB
:records: TC_SUB
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E2-02　減算モデルの生成

実行記録　`ExternalTests.test_TC_SUB` → **passed**
```

:::

:::{dropdown} 合格｜E3-06（ER_TIMEOUT → TC_TIMEOUT）応答停止・既存モデルあり

```{external_result} 合格 · TC_TIMEOUT
:id: ER_TIMEOUT
:records: TC_TIMEOUT
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-06　応答停止・既存モデルあり

実行記録　`ExternalTests.test_TC_TIMEOUT` → **passed**
```

:::

:::{dropdown} 合格｜E3-10（ER_UPPER → TC_UPPER）拡張子.JSON

```{external_result} 合格 · TC_UPPER
:id: ER_UPPER
:records: TC_UPPER
:tool_ver: 67c323a906d9
:spec_rev: ee3cdc936a1c
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T023927.153776Z
:verdict: passed

検証内容　E3-10　拡張子.JSON

実行記録　`ExternalTests.test_TC_UPPER` → **passed**
```

:::

::::
