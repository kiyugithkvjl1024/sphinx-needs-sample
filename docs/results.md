---
orphan: true
---

# テスト実行結果

本資料は、テスト仕様書（{doc}`index`）に記載したテスト項目の実行結果を記録する独立した文書である。対応する仕様の定義は {doc}`spec`、全体の網羅性判定は {doc}`coverage` を参照する。

**合格 57件** / **不合格 0件** / **実行エラー 0件** / **未実施 0件**

実行環境は `Linux-Python3.11.15-Tk-MATLAB-stub`、実行回は `20261229T010220.583950Z`（UTC）である。
ツール版は `67c323a906d9`、仕様版は `9e9af4433d46` である。

外部テストは Tk の画面を起動し、ボタンと入力欄を操作する。ファイル選択では OS のダイアログの戻り値を指定する。モデル生成には別プロセスの Python 製 MATLAB スタブを使う。実際の MATLAB、Simulink、Windows バッチは今回の実行対象外である。

`python tests/record_results.py` が実行した unittest の結果である。ツール版はツール一式、仕様版は仕様原稿とテストコードの内容から算出する。

```{needtable}
:filter: type in ("unit_result", "external_result")
:columns: id;records as "項目";type_name as "種別";verdict as "判定"
```

## 単体テスト結果

```{unit_result} 合格 · TC_ALIAS
:id: UR_ALIAS
:records: TC_ALIAS
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U3-06　出力とログが同一

実行記録　`UnitTests.test_TC_ALIAS` → **passed**
```

```{unit_result} 合格 · TC_BAD_JSON
:id: UR_BAD_JSON
:records: TC_BAD_JSON
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U3-02　不正JSON

実行記録　`UnitTests.test_TC_BAD_JSON` → **passed**
```

```{unit_result} 合格 · TC_BAD_MODEL
:id: UR_BAD_MODEL
:records: TC_BAD_MODEL
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U3-03　ブロック欠落

実行記録　`UnitTests.test_TC_BAD_MODEL` → **passed**
```

```{unit_result} 合格 · TC_BLOCK_ADD
:id: UR_BLOCK_ADD
:records: TC_BLOCK_ADD
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U2-01　加算の構築

実行記録　`UnitTests.test_TC_BLOCK_ADD` → **passed**
```

```{unit_result} 合格 · TC_BLOCK_DIVIDE
:id: UR_BLOCK_DIVIDE
:records: TC_BLOCK_DIVIDE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U2-04　除算の構築

実行記録　`UnitTests.test_TC_BLOCK_DIVIDE` → **passed**
```

```{unit_result} 合格 · TC_BLOCK_MULTIPLY
:id: UR_BLOCK_MULTIPLY
:records: TC_BLOCK_MULTIPLY
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U2-03　乗算の構築

実行記録　`UnitTests.test_TC_BLOCK_MULTIPLY` → **passed**
```

```{unit_result} 合格 · TC_BLOCK_SUBTRACT
:id: UR_BLOCK_SUBTRACT
:records: TC_BLOCK_SUBTRACT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U2-02　減算の構築

実行記録　`UnitTests.test_TC_BLOCK_SUBTRACT` → **passed**
```

```{unit_result} 合格 · TC_DECIMAL
:id: UR_DECIMAL
:records: TC_DECIMAL
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U1-07　小数を拒否

実行記録　`UnitTests.test_TC_DECIMAL` → **passed**
```

```{unit_result} 合格 · TC_EXIT
:id: UR_EXIT
:records: TC_EXIT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U3-01　異常終了

実行記録　`UnitTests.test_TC_EXIT` → **passed**
```

```{unit_result} 合格 · TC_EXTRA
:id: UR_EXTRA
:records: TC_EXTRA
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U1-08　演算子が複数

実行記録　`UnitTests.test_TC_EXTRA` → **passed**
```

```{unit_result} 合格 · TC_LOG_ERROR
:id: UR_LOG_ERROR
:records: TC_LOG_ERROR
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U3-05　ログ先がディレクトリ

実行記録　`UnitTests.test_TC_LOG_ERROR` → **passed**
```

```{unit_result} 合格 · TC_LONG
:id: UR_LONG
:records: TC_LONG
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U1-04　左辺が5桁

実行記録　`UnitTests.test_TC_LONG` → **passed**
```

```{unit_result} 合格 · TC_LONG_RIGHT
:id: UR_LONG_RIGHT
:records: TC_LONG_RIGHT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U1-05　右辺が5桁

実行記録　`UnitTests.test_TC_LONG_RIGHT` → **passed**
```

```{unit_result} 合格 · TC_MAX
:id: UR_MAX
:records: TC_MAX
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U1-02　両辺が上限

実行記録　`UnitTests.test_TC_MAX` → **passed**
```

```{unit_result} 合格 · TC_MIN
:id: UR_MIN
:records: TC_MIN
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U1-01　最小の整数

実行記録　`UnitTests.test_TC_MIN` → **passed**
```

```{unit_result} 合格 · TC_PAD
:id: UR_PAD
:records: TC_PAD
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U1-03　先頭ゼロを十進数で解釈

実行記録　`UnitTests.test_TC_PAD` → **passed**
```

```{unit_result} 合格 · TC_SAVE_ERROR
:id: UR_SAVE_ERROR
:records: TC_SAVE_ERROR
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U3-04　置換拒否

実行記録　`UnitTests.test_TC_SAVE_ERROR` → **passed**
```

```{unit_result} 合格 · TC_ZERO
:id: UR_ZERO
:records: TC_ZERO
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　U1-06　先頭ゼロを含むゼロ除算

実行記録　`UnitTests.test_TC_ZERO` → **passed**
```

## 外部テスト結果

```{external_result} 合格 · TC_ADD
:id: ER_ADD
:records: TC_ADD
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E2-01　加算モデルの生成

実行記録　`ExternalTests.test_TC_ADD` → **passed**
```

```{external_result} 合格 · TC_BACK
:id: ER_BACK
:records: TC_BACK
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-03　末尾だけ削除

実行記録　`ExternalTests.test_TC_BACK` → **passed**
```

```{external_result} 合格 · TC_BACK_EMPTY
:id: ER_BACK_EMPTY
:records: TC_BACK_EMPTY
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-15　空の式表示で削除

実行記録　`ExternalTests.test_TC_BACK_EMPTY` → **passed**
```

```{external_result} 合格 · TC_BACK_ONE
:id: ER_BACK_ONE
:records: TC_BACK_ONE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-16　1文字の式表示で削除

実行記録　`ExternalTests.test_TC_BACK_ONE` → **passed**
```

```{external_result} 合格 · TC_BACK_REPEAT
:id: ER_BACK_REPEAT
:records: TC_BACK_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-17　複数文字の式表示で連続削除

実行記録　`ExternalTests.test_TC_BACK_REPEAT` → **passed**
```

```{external_result} 合格 · TC_CANCEL
:id: ER_CANCEL
:records: TC_CANCEL
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-06　キャンセル

実行記録　`ExternalTests.test_TC_CANCEL` → **passed**
```

```{external_result} 合格 · TC_CLEAR
:id: ER_CLEAR
:records: TC_CLEAR
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-04　全体を消去

実行記録　`ExternalTests.test_TC_CLEAR` → **passed**
```

```{external_result} 合格 · TC_CLEAR_EMPTY
:id: ER_CLEAR_EMPTY
:records: TC_CLEAR_EMPTY
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-18　空の式表示でクリア

実行記録　`ExternalTests.test_TC_CLEAR_EMPTY` → **passed**
```

```{external_result} 合格 · TC_CLEAR_ONE
:id: ER_CLEAR_ONE
:records: TC_CLEAR_ONE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-19　1文字の式表示でクリア

実行記録　`ExternalTests.test_TC_CLEAR_ONE` → **passed**
```

```{external_result} 合格 · TC_CLEAR_REPEAT
:id: ER_CLEAR_REPEAT
:records: TC_CLEAR_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-20　複数文字の式表示で連続クリア

実行記録　`ExternalTests.test_TC_CLEAR_REPEAT` → **passed**
```

```{external_result} 合格 · TC_CLOSE_WAIT
:id: ER_CLOSE_WAIT
:records: TC_CLOSE_WAIT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E4-02　生成中の終了要求と保存完了待ち

実行記録　`ExternalTests.test_TC_CLOSE_WAIT` → **passed**
```

```{external_result} 合格 · TC_DIGIT
:id: ER_DIGIT
:records: TC_DIGIT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-01　数字を順に追記

実行記録　`ExternalTests.test_TC_DIGIT` → **passed**
```

```{external_result} 合格 · TC_DIGITS
:id: ER_DIGITS
:records: TC_DIGITS
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-08　上限を超える桁数

実行記録　`ExternalTests.test_TC_DIGITS` → **passed**
```

```{external_result} 合格 · TC_DIGIT_ONE
:id: ER_DIGIT_ONE
:records: TC_DIGIT_ONE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-10　数字を1回入力

実行記録　`ExternalTests.test_TC_DIGIT_ONE` → **passed**
```

```{external_result} 合格 · TC_DIGIT_REPEAT
:id: ER_DIGIT_REPEAT
:records: TC_DIGIT_REPEAT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-11　同じ数字を連続入力

実行記録　`ExternalTests.test_TC_DIGIT_REPEAT` → **passed**
```

```{external_result} 合格 · TC_DIV
:id: ER_DIV
:records: TC_DIV
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E2-04　除算モデルの生成

実行記録　`ExternalTests.test_TC_DIV` → **passed**
```

```{external_result} 合格 · TC_DIV_ONE
:id: ER_DIV_ONE
:records: TC_DIV_ONE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E2-05　除算モデルの生成（除数1）

実行記録　`ExternalTests.test_TC_DIV_ONE` → **passed**
```

```{external_result} 合格 · TC_DIV_ZERO
:id: ER_DIV_ZERO
:records: TC_DIV_ZERO
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-09　除数がゼロ

実行記録　`ExternalTests.test_TC_DIV_ZERO` → **passed**
```

```{external_result} 合格 · TC_EXTENSION
:id: ER_EXTENSION
:records: TC_EXTENSION
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-08　拡張子.txt

実行記録　`ExternalTests.test_TC_EXTENSION` → **passed**
```

```{external_result} 合格 · TC_INCOMPLETE
:id: ER_INCOMPLETE
:records: TC_INCOMPLETE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-07　右辺なし

実行記録　`ExternalTests.test_TC_INCOMPLETE` → **passed**
```

```{external_result} 合格 · TC_MUL
:id: ER_MUL
:records: TC_MUL
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E2-03　乗算モデルの生成

実行記録　`ExternalTests.test_TC_MUL` → **passed**
```

```{external_result} 合格 · TC_NEW_LOG
:id: ER_NEW_LOG
:records: TC_NEW_LOG
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-03　既存モデルを置換して新規記録

実行記録　`ExternalTests.test_TC_NEW_LOG` → **passed**
```

```{external_result} 合格 · TC_NO_DIR
:id: ER_NO_DIR
:records: TC_NO_DIR
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-09　親なし

実行記録　`ExternalTests.test_TC_NO_DIR` → **passed**
```

```{external_result} 合格 · TC_OPERATOR
:id: ER_OPERATOR
:records: TC_OPERATOR
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-02　加算キーと内部記号

実行記録　`ExternalTests.test_TC_OPERATOR` → **passed**
```

```{external_result} 合格 · TC_OP_DIVIDE
:id: ER_OP_DIVIDE
:records: TC_OP_DIVIDE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-14　除算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_DIVIDE` → **passed**
```

```{external_result} 合格 · TC_OP_MINUS
:id: ER_OP_MINUS
:records: TC_OP_MINUS
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-12　減算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_MINUS` → **passed**
```

```{external_result} 合格 · TC_OP_MULTIPLY
:id: ER_OP_MULTIPLY
:records: TC_OP_MULTIPLY
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-13　乗算キーと内部記号

実行記録　`ExternalTests.test_TC_OP_MULTIPLY` → **passed**
```

```{external_result} 合格 · TC_OVERWRITE
:id: ER_OVERWRITE
:records: TC_OVERWRITE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-02　既存モデルを置換して追記

実行記録　`ExternalTests.test_TC_OVERWRITE` → **passed**
```

```{external_result} 合格 · TC_PICK
:id: ER_PICK
:records: TC_PICK
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E1-05　別名を選択

実行記録　`ExternalTests.test_TC_PICK` → **passed**
```

```{external_result} 合格 · TC_PROTECT
:id: ER_PROTECT
:records: TC_PROTECT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-05　ブロック欠落・既存モデルあり

実行記録　`ExternalTests.test_TC_PROTECT` → **passed**
```

```{external_result} 合格 · TC_RELATIVE
:id: ER_RELATIVE
:records: TC_RELATIVE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-07　相対パス

実行記録　`ExternalTests.test_TC_RELATIVE` → **passed**
```

```{external_result} 合格 · TC_RESPONSE
:id: ER_RESPONSE
:records: TC_RESPONSE
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-04　ブロック欠落・既存モデルなし

実行記録　`ExternalTests.test_TC_RESPONSE` → **passed**
```

```{external_result} 合格 · TC_RETRY
:id: ER_RETRY
:records: TC_RETRY
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E4-01　生成中の再操作と完了後の復帰

実行記録　`ExternalTests.test_TC_RETRY` → **passed**
```

```{external_result} 合格 · TC_SAME_PATH
:id: ER_SAME_PATH
:records: TC_SAME_PATH
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-12　モデルとログのパスが競合

実行記録　`ExternalTests.test_TC_SAME_PATH` → **passed**
```

```{external_result} 合格 · TC_SAVE_FAIL
:id: ER_SAVE_FAIL
:records: TC_SAVE_FAIL
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-11　既存モデルの置換に失敗

実行記録　`ExternalTests.test_TC_SAVE_FAIL` → **passed**
```

```{external_result} 合格 · TC_START
:id: ER_START
:records: TC_START
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-01　生成と終了を確認

実行記録　`ExternalTests.test_TC_START` → **passed**
```

```{external_result} 合格 · TC_SUB
:id: ER_SUB
:records: TC_SUB
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E2-02　減算モデルの生成

実行記録　`ExternalTests.test_TC_SUB` → **passed**
```

```{external_result} 合格 · TC_TIMEOUT
:id: ER_TIMEOUT
:records: TC_TIMEOUT
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-06　応答停止・既存モデルあり

実行記録　`ExternalTests.test_TC_TIMEOUT` → **passed**
```

```{external_result} 合格 · TC_UPPER
:id: ER_UPPER
:records: TC_UPPER
:tool_ver: 67c323a906d9
:spec_rev: 9e9af4433d46
:env: Linux-Python3.11.15-Tk-MATLAB-stub
:run: 20261229T010220.583950Z
:verdict: passed

検証内容　E3-10　拡張子.JSON

実行記録　`ExternalTests.test_TC_UPPER` → **passed**
```
