# 模擬テスト結果

以下は結果項目の書き方と監査を確認するための模擬データです。
MATLAB で実行した成績や実測証跡は含みません。

```{needtable}
:filter: type in ("unit_result", "external_result")
:columns: id;records as "テスト項目";tool_ver as "対象版";spec_rev as "仕様版";env as "環境";run as "実行回";verdict as "判定"
```

## 単体テスト結果

```{unit_result} 模擬結果 TC_COL_VALID
:id: UR_COL_VALID
:records: TC_COL_VALID
:tool_ver: v1.4.0
:spec_rev: S3
:env: MATLAB-R2024b-Win11
:run: R12
:verdict: passed

必須3列を渡すと例外なしで終了した（模擬）。
```

```{unit_result} 模擬結果 TC_COL_MISSING
:id: UR_COL_MISSING
:records: TC_COL_MISSING
:tool_ver: v1.4.0
:spec_rev: S3
:env: MATLAB-R2024b-Win11
:run: R12
:verdict: passed

Unit 列の欠落時に `Tool:CsvMissingColumn` を送出した（模擬）。
```

## 外部テスト結果

```{external_result} 模擬結果 TC_ROWS_999
:id: ER_ROWS_999
:records: TC_ROWS_999
:tool_ver: v1.4.0
:spec_rev: S3
:env: MATLAB-R2024b-Win11
:run: R12
:verdict: passed

999行で正常終了し、戻り値・保存件数・内容が期待値と一致した（模擬）。
```

```{external_result} 模擬結果 TC_ROWS_1000
:id: ER_ROWS_1000
:records: TC_ROWS_1000
:tool_ver: v1.4.0
:spec_rev: S3
:env: MATLAB-R2024b-Win11
:run: R12
:verdict: passed

1,000行で正常終了し、戻り値・保存件数・内容が期待値と一致した（模擬）。
```

```{external_result} 模擬結果 TC_ROWS_1001
:id: ER_ROWS_1001
:records: TC_ROWS_1001
:tool_ver: v1.4.0
:spec_rev: S3
:env: MATLAB-R2024b-Win11
:run: R12
:verdict: passed

上限超過の例外 ID が一致し、既存の5件が維持された（模擬）。
```

```{external_result} 模擬結果 TC_MISSING_COL
:id: ER_MISSING_COL
:records: TC_MISSING_COL
:tool_ver: v1.4.0
:spec_rev: S3
:env: MATLAB-R2024b-Win11
:run: R12
:verdict: passed

必須列欠落の例外 ID が一致し、既存の5件が維持された（模擬）。
```

```{external_result} 模擬結果 TC_RECOVER
:id: ER_RECOVER
:records: TC_RECOVER
:tool_ver: v1.4.0
:spec_rev: S3
:env: MATLAB-R2024b-Win11
:run: R12
:verdict: passed

同じセッションで3件を追加し、既存5件を含む全8件が期待値と一致した（模擬）。
```
