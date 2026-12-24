# テスト実行結果

**合格 15件** / **不合格 0件** / **実行エラー 0件** / **未実施 1件**

実行環境は `Linux-Python3.11.15-stub`、実行回は `20261224T154433.647885Z`（UTC）です。
ツール版は `6ba79f0b71b0`、仕様版は `5e7941fc8828` です。

外部テストの経路は **main.py を直接起動（バッチ相当）** です。変換には Python スタブを使用しました。
MATLAB 本体と `importSignals.m` の動作はこのテストの対象外です。

`python tests/record_results.py` が実行した unittest の結果です。ツール版はツール一式、仕様版は仕様原稿とテストコードの内容から算出します。

```{needtable}
:filter: type in ("unit_result", "external_result")
:columns: id;records as "項目";type_name as "種別";verdict as "判定"
```

## 単体テスト結果

```{unit_result} 合格 · TC_COL_BOM_MISSING
:id: UR_COL_BOM_MISSING
:records: TC_COL_BOM_MISSING
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　BOM 付きでも Unit 列を欠く CSV は必須列欠落として拒否する。

実行記録　`UnitTests.test_TC_COL_BOM_MISSING` → **passed**
```

```{unit_result} 合格 · TC_COL_MISSING
:id: UR_COL_MISSING
:records: TC_COL_MISSING
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　Unit 列を欠く CSV を必須列欠落として拒否する。

実行記録　`UnitTests.test_TC_COL_MISSING` → **passed**
```

```{unit_result} 合格 · TC_COL_PLAIN
:id: UR_COL_PLAIN
:records: TC_COL_PLAIN
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　BOM なしの正常な CSV を読み込み、全項目を保持する。

実行記録　`UnitTests.test_TC_COL_PLAIN` → **passed**
```

```{unit_result} 合格 · TC_COL_VALID
:id: UR_COL_VALID
:records: TC_COL_VALID
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　BOM 付きの正常な CSV を読み込み、全項目を保持する。

実行記録　`UnitTests.test_TC_COL_VALID` → **passed**
```

```{unit_result} 合格 · TC_INI
:id: UR_INI
:records: TC_INI
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　INI から設定値の型と、設定ファイル基準の相対パスを取得する。

実行記録　`UnitTests.test_TC_INI` → **passed**
```

```{unit_result} 合格 · TC_INI_BAD
:id: UR_INI_BAD
:records: TC_INI_BAD
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　整数として解釈できない max_rows を設定不備として拒否する。

実行記録　`UnitTests.test_TC_INI_BAD` → **passed**
```

```{unit_result} 合格 · TC_STUB
:id: UR_STUB
:records: TC_STUB
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　スタブが1件の JSON 要求に対し、件数と配列を含む応答を返す。

実行記録　`UnitTests.test_TC_STUB` → **passed**
```

```{unit_result} 合格 · TC_STUB_EMPTY
:id: UR_STUB_EMPTY
:records: TC_STUB_EMPTY
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　スタブが0件の JSON 要求に対し、件数0と空配列を返す。

実行記録　`UnitTests.test_TC_STUB_EMPTY` → **passed**
```

```{unit_result} 合格 · TC_STUB_MULTI
:id: UR_STUB_MULTI
:records: TC_STUB_MULTI
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　スタブが3件の JSON 要求に対し、件数と入力順の全件を返す。

実行記録　`UnitTests.test_TC_STUB_MULTI` → **passed**
```

## 外部テスト結果

```{external_result} 未実施 · TC_BATCH
:id: ER_BATCH
:records: TC_BATCH
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: skipped

検証内容　cmd.exe でバッチを起動し、設定引数の受け渡しと正常・異常の終了コードの伝達を確認する。

実行記録　`ExternalTests.test_TC_BATCH` → **skipped**（Windows の cmd.exe とバッチ実行が必要）
```

```{external_result} 合格 · TC_MISSING_COL
:id: ER_MISSING_COL
:records: TC_MISSING_COL
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　必須列欠落を拒否し、既存出力をバイト単位で保持する。

実行記録　`ExternalTests.test_TC_MISSING_COL` → **passed**
```

```{external_result} 合格 · TC_RECOVER
:id: ER_RECOVER
:records: TC_RECOVER
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　異常終了後に同じ出力先へ正常データ3件を取り込み、出力を全置換する。

実行記録　`ExternalTests.test_TC_RECOVER` → **passed**
```

```{external_result} 合格 · TC_REPLACE
:id: ER_REPLACE
:records: TC_REPLACE
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　正常な CSV を取り込み、既存の5件を新しい3件で全置換する。

実行記録　`ExternalTests.test_TC_REPLACE` → **passed**
```

```{external_result} 合格 · TC_ROWS_1000
:id: ER_ROWS_1000
:records: TC_ROWS_1000
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　上限ちょうどの1000件を取り込み、出力全体を照合する。

実行記録　`ExternalTests.test_TC_ROWS_1000` → **passed**
```

```{external_result} 合格 · TC_ROWS_1001
:id: ER_ROWS_1001
:records: TC_ROWS_1001
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　上限超過を拒否し、既存出力をバイト単位で保持する。

実行記録　`ExternalTests.test_TC_ROWS_1001` → **passed**
```

```{external_result} 合格 · TC_ROWS_999
:id: ER_ROWS_999
:records: TC_ROWS_999
:tool_ver: 6ba79f0b71b0
:spec_rev: 5e7941fc8828
:env: Linux-Python3.11.15-stub
:run: 20261224T154433.647885Z
:verdict: passed

検証内容　上限直前の999件を起動経路から取り込み、出力全体を照合する。

実行記録　`ExternalTests.test_TC_ROWS_999` → **passed**
```
