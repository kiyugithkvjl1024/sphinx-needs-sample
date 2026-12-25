# テスト実行結果

**合格 36件** / **不合格 0件** / **実行エラー 0件** / **未実施 2件**

実行環境は `Linux-Python3.11.15-stub-no-matlab`、実行回は `20261225T162300.995433Z`（UTC）です。
ツール版は `6ba79f0b71b0`、仕様版は `815f6df0c472` です。

外部テストの経路は **main.py を直接起動（バッチ相当）** です。変換には原則として Python スタブを使います。
`TC_MATLAB` だけは MATLAB で `importSignals.m` を呼び出します。未実施の理由は各結果に記載しています。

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
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　BOM 付きでも Unit 列を欠く CSV は必須列欠落として拒否する。

実行記録　`UnitTests.test_TC_COL_BOM_MISSING` → **passed**
```

```{unit_result} 合格 · TC_COL_MISSING
:id: UR_COL_MISSING
:records: TC_COL_MISSING
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　Unit 列を欠く CSV を必須列欠落として拒否する。

実行記録　`UnitTests.test_TC_COL_MISSING` → **passed**
```

```{unit_result} 合格 · TC_COL_PLAIN
:id: UR_COL_PLAIN
:records: TC_COL_PLAIN
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　BOM なしの正常な CSV を読み込み、全項目を保持する。

実行記録　`UnitTests.test_TC_COL_PLAIN` → **passed**
```

```{unit_result} 合格 · TC_COL_VALID
:id: UR_COL_VALID
:records: TC_COL_VALID
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　BOM 付きの正常な CSV を読み込み、全項目を保持する。

実行記録　`UnitTests.test_TC_COL_VALID` → **passed**
```

```{unit_result} 合格 · TC_INI
:id: UR_INI
:records: TC_INI
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　INI から設定値の型と、設定ファイル基準の相対パスを取得する。

実行記録　`UnitTests.test_TC_INI` → **passed**
```

```{unit_result} 合格 · TC_INI_BAD
:id: UR_INI_BAD
:records: TC_INI_BAD
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　整数として解釈できない max_rows を設定不備として拒否する。

実行記録　`UnitTests.test_TC_INI_BAD` → **passed**
```

```{unit_result} 合格 · TC_STUB
:id: UR_STUB
:records: TC_STUB
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　スタブが1件の JSON 要求に対し、件数と配列を含む応答を返す。

実行記録　`UnitTests.test_TC_STUB` → **passed**
```

```{unit_result} 合格 · TC_STUB_EMPTY
:id: UR_STUB_EMPTY
:records: TC_STUB_EMPTY
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　スタブが0件の JSON 要求に対し、件数0と空配列を返す。

実行記録　`UnitTests.test_TC_STUB_EMPTY` → **passed**
```

```{unit_result} 合格 · TC_STUB_MULTI
:id: UR_STUB_MULTI
:records: TC_STUB_MULTI
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　スタブが3件の JSON 要求に対し、件数と入力順の全件を返す。

実行記録　`UnitTests.test_TC_STUB_MULTI` → **passed**
```

## 外部テスト結果

```{external_result} 未実施 · TC_BATCH
:id: ER_BATCH
:records: TC_BATCH
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: skipped

検証内容　cmd.exe でバッチを起動し、設定引数の受け渡しと正常・異常の終了コードの伝達を確認する。

実行記録　`ExternalTests.test_TC_BATCH` → **skipped**（Windows の cmd.exe とバッチ実行が必要）
```

```{external_result} 合格 · TC_CSV_DUP_NAME
:id: ER_CSV_DUP_NAME
:records: TC_CSV_DUP_NAME
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　Name が同じ信号2件を入力順のまま出力する。

実行記録　`ExternalTests.test_TC_CSV_DUP_NAME` → **passed**
```

```{external_result} 合格 · TC_CSV_EMPTY_NAME
:id: ER_CSV_EMPTY_NAME
:records: TC_CSV_EMPTY_NAME
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　Name の空セルを空文字のまま出力する。

実行記録　`ExternalTests.test_TC_CSV_EMPTY_NAME` → **passed**
```

```{external_result} 合格 · TC_CSV_EMPTY_TYPE
:id: ER_CSV_EMPTY_TYPE
:records: TC_CSV_EMPTY_TYPE
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　DataType の空セルを空文字のまま出力する。

実行記録　`ExternalTests.test_TC_CSV_EMPTY_TYPE` → **passed**
```

```{external_result} 合格 · TC_CSV_EMPTY_UNIT
:id: ER_CSV_EMPTY_UNIT
:records: TC_CSV_EMPTY_UNIT
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　Unit の空セルを空文字のまま出力する。

実行記録　`ExternalTests.test_TC_CSV_EMPTY_UNIT` → **passed**
```

```{external_result} 合格 · TC_CSV_EXTRA
:id: ER_CSV_EXTRA
:records: TC_CSV_EXTRA
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　余分な Comment 列を出力に含めず、必須3列を保持する。

実行記録　`ExternalTests.test_TC_CSV_EXTRA` → **passed**
```

```{external_result} 合格 · TC_CSV_HEADER
:id: ER_CSV_HEADER
:records: TC_CSV_HEADER
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　ヘッダーのみの CSV から件数0と空配列を生成する。

実行記録　`ExternalTests.test_TC_CSV_HEADER` → **passed**
```

```{external_result} 合格 · TC_CSV_ORDER
:id: ER_CSV_ORDER
:records: TC_CSV_ORDER
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　列順が異なる CSV を列名で読み取り、同じ信号を出力する。

実行記録　`ExternalTests.test_TC_CSV_ORDER` → **passed**
```

```{external_result} 合格 · TC_INI_MISSING
:id: ER_INI_MISSING
:records: TC_INI_MISSING
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　存在しない INI を設定エラーとして扱い、既存出力を保持する。

実行記録　`ExternalTests.test_TC_INI_MISSING` → **passed**
```

```{external_result} 合格 · TC_INPUT_DENIED
:id: ER_INPUT_DENIED
:records: TC_INPUT_DENIED
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　読取権限のない入力で取込を中止し、既存出力を保持する。

実行記録　`ExternalTests.test_TC_INPUT_DENIED` → **passed**
```

```{external_result} 合格 · TC_INPUT_MISSING
:id: ER_INPUT_MISSING
:records: TC_INPUT_MISSING
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　存在しない入力を指定すると取込を中止し、既存出力を保持する。

実行記録　`ExternalTests.test_TC_INPUT_MISSING` → **passed**
```

```{external_result} 合格 · TC_INPUT_TXT
:id: ER_INPUT_TXT
:records: TC_INPUT_TXT
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　拡張子が .txt でも CSV として成立する入力を取り込む。

実行記録　`ExternalTests.test_TC_INPUT_TXT` → **passed**
```

```{external_result} 合格 · TC_LIMIT_NEGATIVE
:id: ER_LIMIT_NEGATIVE
:records: TC_LIMIT_NEGATIVE
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限-1を設定エラーとして扱い、既存出力を保持する。

実行記録　`ExternalTests.test_TC_LIMIT_NEGATIVE` → **passed**
```

```{external_result} 合格 · TC_LIMIT_ONE
:id: ER_LIMIT_ONE
:records: TC_LIMIT_ONE
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限を最小の1に設定し、データ1行を取り込む。

実行記録　`ExternalTests.test_TC_LIMIT_ONE` → **passed**
```

```{external_result} 合格 · TC_LIMIT_ONE_OVER
:id: ER_LIMIT_ONE_OVER
:records: TC_LIMIT_ONE_OVER
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限1に対して2行を拒否し、既存出力を保持する。

実行記録　`ExternalTests.test_TC_LIMIT_ONE_OVER` → **passed**
```

```{external_result} 合格 · TC_LIMIT_TEXT
:id: ER_LIMIT_TEXT
:records: TC_LIMIT_TEXT
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限の文字列 ten を設定エラーとして扱い、既存出力を保持する。

実行記録　`ExternalTests.test_TC_LIMIT_TEXT` → **passed**
```

```{external_result} 合格 · TC_LIMIT_ZERO
:id: ER_LIMIT_ZERO
:records: TC_LIMIT_ZERO
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限0を設定エラーとして扱い、既存出力を保持する。

実行記録　`ExternalTests.test_TC_LIMIT_ZERO` → **passed**
```

```{external_result} 未実施 · TC_MATLAB
:id: ER_MATLAB
:records: TC_MATLAB
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: skipped

検証内容　MATLAB 経由で信号1件を取り込み、出力全体を照合する。

実行記録　`ExternalTests.test_TC_MATLAB` → **skipped**（PATH 上に MATLAB が必要）
```

```{external_result} 合格 · TC_MISSING_COL
:id: ER_MISSING_COL
:records: TC_MISSING_COL
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　必須列欠落を拒否し、既存出力をバイト単位で保持する。

実行記録　`ExternalTests.test_TC_MISSING_COL` → **passed**
```

```{external_result} 合格 · TC_OUTPUT_CREATE
:id: ER_OUTPUT_CREATE
:records: TC_OUTPUT_CREATE
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　出力フォルダがなければ作成し、信号1件を出力する。

実行記録　`ExternalTests.test_TC_OUTPUT_CREATE` → **passed**
```

```{external_result} 合格 · TC_OUTPUT_DENIED
:id: ER_OUTPUT_DENIED
:records: TC_OUTPUT_DENIED
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　出力フォルダに書き込めない場合は既存出力を保持する。

実行記録　`ExternalTests.test_TC_OUTPUT_DENIED` → **passed**
```

```{external_result} 合格 · TC_OUTPUT_PARENT_DENIED
:id: ER_OUTPUT_PARENT_DENIED
:records: TC_OUTPUT_PARENT_DENIED
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　親に作成権限がない場合は出力フォルダもファイルも作成されない。

実行記録　`ExternalTests.test_TC_OUTPUT_PARENT_DENIED` → **passed**
```

```{external_result} 合格 · TC_RECOVER
:id: ER_RECOVER
:records: TC_RECOVER
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　異常終了後に同じ出力先へ正常データ3件を取り込み、出力を全置換する。

実行記録　`ExternalTests.test_TC_RECOVER` → **passed**
```

```{external_result} 合格 · TC_REPLACE
:id: ER_REPLACE
:records: TC_REPLACE
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　正常な CSV を取り込み、既存の5件を新しい3件で全置換する。

実行記録　`ExternalTests.test_TC_REPLACE` → **passed**
```

```{external_result} 合格 · TC_ROWS_1000
:id: ER_ROWS_1000
:records: TC_ROWS_1000
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限ちょうどの1000件を取り込み、出力全体を照合する。

実行記録　`ExternalTests.test_TC_ROWS_1000` → **passed**
```

```{external_result} 合格 · TC_ROWS_1000_EXISTING
:id: ER_ROWS_1000_EXISTING
:records: TC_ROWS_1000_EXISTING
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限ちょうどの1000件で既存の5件を全置換する。

実行記録　`ExternalTests.test_TC_ROWS_1000_EXISTING` → **passed**
```

```{external_result} 合格 · TC_ROWS_1001
:id: ER_ROWS_1001
:records: TC_ROWS_1001
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限超過を拒否し、既存出力をバイト単位で保持する。

実行記録　`ExternalTests.test_TC_ROWS_1001` → **passed**
```

```{external_result} 合格 · TC_ROWS_999
:id: ER_ROWS_999
:records: TC_ROWS_999
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限直前の999件を起動経路から取り込み、出力全体を照合する。

実行記録　`ExternalTests.test_TC_ROWS_999` → **passed**
```

```{external_result} 合格 · TC_ROWS_999_EXISTING
:id: ER_ROWS_999_EXISTING
:records: TC_ROWS_999_EXISTING
:tool_ver: 6ba79f0b71b0
:spec_rev: 815f6df0c472
:env: Linux-Python3.11.15-stub-no-matlab
:run: 20261225T162300.995433Z
:verdict: passed

検証内容　上限直前の999件で既存の5件を全置換する。

実行記録　`ExternalTests.test_TC_ROWS_999_EXISTING` → **passed**
```
