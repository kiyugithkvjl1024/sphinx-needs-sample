# 信号定義 CSV 取込の要求・仕様・設計・実装

## 要求・仕様・設計・実装

```{req} CSV の信号定義を上限付きで JSON に取り込む
:id: REQ_CSV_IMP

利用者は、設定された行数上限内の信号定義を CSV から JSON に取り込めること。
必須列の欠落や行数超過を識別でき、既存出力を維持したまま中断できること。
中断後も、次回の正常入力を処理できること。
```

```{spec} 取込コマンドと入出力の契約
:id: SP_CSV
:specifies: REQ_CSV_IMP

Windows では `tool/run.bat` から起動する。Python のエントリポイントは
`python tool/main.py [--config PATH]` とし、引数を省略したときは `main.py` と同じディレクトリにある `config.ini` を読み込む。

`[import]` の既定値は `input=signals.csv`、`output=output/signals.json`、
`max_rows=1000`、`backend=stub` とする。相対パスは INI ファイルを配置したディレクトリを基準とする。
`max_rows` は 1 から 1,000 までの整数とする。0、負数、整数に変換できない文字列、INI ファイルの欠落は設定不正とする。

入力は拡張子を問わず UTF-8（BOM 付きも可）の CSV として読む。`Name`、`DataType`、`Unit` を列名で特定し、列の並び順は問わず、ほかの名前の列は出力しない。
必須3列のヘッダーだけなら0件の空配列を返す。列数がそろっていれば空セルは空文字のまま、同じ `Name` の行もまとめず入力順に残す。
列名の重複やヘッダーとデータの列数の不一致は `CsvInvalidRow` とする。
ヘッダーを除くデータ行数が `max_rows` 以下であれば、
件数を `count` に、各信号の `Name`、`DataType`、`Unit` を持つ全件の配列を `signals` に格納する。
1件の場合の出力例は `{"count": 1, "signals": [{"Name": "信号_1", "DataType": "double", "Unit": "V"}]}`
とする。出力フォルダがなければ作成し、既存の JSON があれば全体を置き換える。

成功時は終了コード 0 を返し、標準出力に件数と選択したバックエンドを `count=N backend=stub` または `count=N backend=matlab` の形式で出力する。標準エラー出力は空とする。
設定不正、必須列欠落、上限超過の際は、それぞれ `ConfigError`、`CsvMissingColumn`、
`CsvRowLimitExceeded` を標準エラー出力に出力する。
入力ファイルがない場合は `ENOENT`、入力の読み取り、出力先への書き込み、出力フォルダの作成を拒否された場合は `EACCES` に対応する OS エラーを標準エラー出力に出す。
これらの異常時は終了コード 1 を返し、標準出力は空とする。既存の JSON はバイト単位で保持し、なければ作成しない。

`backend=stub` では Python スタブを使用し、`backend=matlab` では `matlab -batch` で同梱の MATLAB スタブを起動する。
出力先は JSON とし、Simulink データディクショナリ（`.sldd`）への書き込みは対象外とする。
```

```{spec} 異常終了後に再実行し、正常入力で出力を全置換する
:id: SP_RECOVER
:specifies: REQ_CSV_IMP

必須列を欠く入力で異常終了した後も、同じ出力先に対して正常入力で取込を再実行できる。
異常終了時は既存出力を保持し、次の正常終了時は新しい入力だけで出力を全置換する。
既存5件に対して正常な3行を再入力すると、出力の `count` は3となり、`signals` には新しい3件だけが含まれる。
```

```{design} 起動経路と INI を基準にした設定解決
:id: DS_CSV
:designs: SP_CSV
:design_test: required
:test_reason: 起動元と INI 相対パスの組み合わせ、設定値の型は設定読込の単体テストに絞って確認する。

バッチから Python 本体を引数付きで起動し、子プロセスの終了コードを伝える。
`load_config` は INI の配置先を基準に入出力パスを解決し、上限を整数に変換して範囲を検査する。
バックエンドは設定に従って選び、`{"signals": [...]}` の要求 JSON と
`count`、`signals` を含む応答 JSON を用いてデータを受け渡す。
```

```{design} 検証後に出力ファイルを一度に置き換える
:id: DS_SAVE
:designs: SP_RECOVER
:design_test: optional
:test_reason: 出力の保持と正常な再実行による復帰は、外部テストでファイルを直接観測して確認できる。

`read_signals` で必須列と行数を検査し、バックエンド応答の件数と内容を確認する。
検証を終えたら、出力先と同じディレクトリに一時ファイルを書き出して閉じた後、既存出力を置き換える。
入力や応答の検証で失敗した場合は置換に進まない。
```

```{impl} Windows 起動バッチ
:id: IMP_BATCH
:implements: DS_CSV

{download}`tool/run.bat <../tool/run.bat>` から Python 本体を呼び出し、終了コードを呼び出し元に伝える。
```

```{impl} Python のエントリポイント・CSV 検証・出力更新
:id: IMP_PY
:implements: DS_SAVE

{download}`tool/main.py <../tool/main.py>` に CLI、設定読込、列と行数の検証、バックエンド選択、出力処理を実装する。
```

```{impl} 既定の取込設定
:id: IMP_INI
:implements: DS_CSV

{download}`tool/config.ini <../tool/config.ini>` に入出力パス、行数上限、バックエンドを定義する。
既定の入力には、{download}`tool/signals.csv <../tool/signals.csv>` の信号定義を使う。
取込時のパス解決と設定値の検証は Python の `load_config` が行う。
```

```{impl} Python と MATLAB のバックエンドスタブ
:id: IMP_MATLAB
:implements: DS_CSV

{download}`tool/matlab_stub.py <../tool/matlab_stub.py>` の `import_signals(request_path, response_path)` と
{download}`tool/importSignals.m <../tool/importSignals.m>` の `importSignals(requestPath, responsePath)`
が要求 JSON と応答 JSON の契約を共有する。
```
