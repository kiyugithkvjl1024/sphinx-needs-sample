# 信号定義 CSV 取込ツールと Sphinx-Needs テスト仕様

**Python だけで信号定義 CSV を JSON に変換できます。** Windows の起動バッチ、Python 本体、INI 設定、MATLAB 連携用のスタブを含むサンプルです。架空の信号3件を同梱しています。仕様とテスト結果は MyST で管理します。

[仕様の未網羅を探す](docs/coverage.md) ｜ [要求から実装まで](docs/spec.md) ｜ [テスト項目](docs/items.md) ｜ [実行結果](docs/results.md)

**要求をテストしていても、個別の仕様が抜けることがあります。** この例では、取込コマンドの契約と、異常終了後の再実行を個別の仕様に分けています。それぞれに外部テスト項目があるかを、要求の網羅とは独立して確認できます。

## まず動かす

Python 3.11 以上を用意し、クローンしたディレクトリの直下で実行します。このサンプルツールとその単体・外部テストには pip インストールも MATLAB も不要です。

**Windows のコマンドプロンプト**

```bat
tool\run.bat
type tool\output\signals.json
```

バッチは `py -3` を優先し、ランチャーが見つからない場合は `python` を使います。エクスプローラーからのダブルクリックでも、入出力のパスは設定ファイルの場所を基準に解決されます。

**Linux・macOS またはバッチを使わない場合**

```sh
python3 tool/main.py
cat tool/output/signals.json
```

成功すると `count=3 backend=stub` が表示されます。出力の `count` は 3、`signals` の先頭は `{"Name": "DemoSpeed", "DataType": "double", "Unit": "m/s"}` です。**正常時は出力ファイルを全件置き換えます。** 既定の `tool/output/` は Git 管理外です。

### 入力とバックエンドを変える

[config.ini](tool/config.ini) をコピーし、`[import]` の設定を変更します。たとえば `tool/my.ini` を用意したら `python tool/main.py --config tool/my.ini` または `tool\run.bat --config tool\my.ini` で起動します。空白を含むパスは二重引用符で囲みます。

| 設定 | 既定値 | 意味 |
| --- | --- | --- |
| `input` | `signals.csv` | [見本](tool/signals.csv)と同じ形式の UTF-8 CSV（BOM 付きも可）。必須列は Name、DataType、Unit |
| `output` | `output/signals.json` | 入力・設定ファイルとは別の出力先。相対パスはいずれも INI ファイルの配置場所が基準 |
| `max_rows` | `1000` | ヘッダーを除くデータ行数の上限。1〜1,000 の整数 |
| `backend` | `stub` | Python スタブを使う。`matlab` を指定すると MATLAB 版を起動 |

[取込仕様 SP_CSV](docs/spec.md) では、拡張子にかかわらず CSV を列名で読み、必須3列だけを入力順に出力します。ヘッダーのみなら0件、空セルは空文字とし、同名の信号もすべて残します。出力フォルダがなければ作成します。

INI がない場合や上限が 0、負数、整数以外の場合など、設定不備時は `ConfigError`、必須列欠落時は `CsvMissingColumn`、上限超過時は `CsvRowLimitExceeded` を標準エラー出力に出し、終了コード 1 で終了して既存出力を保持します。

[Python スタブ](tool/matlab_stub.py)の `import_signals(request_path, response_path)` と [MATLAB 関数](tool/importSignals.m)の `importSignals(requestPath, responsePath)` は、要求ファイルの `{"signals": [...]}` を受け取り、応答ファイルに `{"count": N, "signals": [...]}` を書き出します。信号が1件の場合でも配列のまま出力します。Python 本体はその応答を照合してから保存します。

`backend=matlab` には PATH 上の `matlab` と `-batch` 対応の MATLAB が必要です。見つからない場合は `BackendError` で終了します。同梱の .m ファイルも入出力を再現するスタブであり、実際の Simulink データディクショナリ（.sldd）は変更しません。

## 機能ごとのテスト仕様書

ビルド後、まず `_build/html/features/import.html` を開きます。「行数上限の境界」の星取り表で「入力行数」の「1000」を横にたどると、**E1-02** と **E1-07** に ○ があります。2列を下にたどると「既存出力」はそれぞれ「なし」と「5件」です。列見出しの No. をクリックすると、直下の項目表で対応する行が強調されます。入力条件と、終了コード・標準出力・標準エラー・出力 JSON に対する期待値を確認できます。項目表の No. をクリックすると手順と合否基準に移動します。GitHub 上の MyST 原稿は、ビルド時にこれらの表を生成するための定義です。

| 機能と原稿 | 種別 | 節で組み合わせる観点 | 項目 No. |
| --- | --- | --- | --- |
| [INI 設定の解決](docs/features/config.md) | 単体 | パス指定と上限設定 | U1-01〜02 |
| [CSV の列と文字コードの読取](docs/features/csv.md) | 単体 | BOM の有無と必須列の有無 | U2-01〜04 |
| [スタブの JSON 応答](docs/features/stub.md) | 単体 | 信号数と配列の形 | U3-01〜03 |
| [取込コマンドの実行](docs/features/import.md) | 外部 | 行数境界、必須列、起動、入力ファイル、CSV の内容、INI、MATLAB の7節 | E1-01〜24 |
| [JSON 出力の更新と復帰](docs/features/output.md) | 外部 | 直前の処理と出力更新、出力フォルダの作成と書き込みの2節 | E2-01〜05 |

**単体テスト仕様・外部テスト仕様は、それぞれ観点グループとテスト項目を内包します。** 1機能に1つのテスト仕様 need を置き、観点グループごとに節を設けます。結果は別の原稿で管理します。

```text
要求 REQ_CSV_IMP
 ├─ 仕様 SP_CSV     → 設計 DS_CSV  → 実装 IMP_BATCH / IMP_INI / IMP_MATLAB
 ├─ 仕様 SP_RECOVER → 設計 DS_SAVE → 実装 IMP_PY
 ├─ 単体テスト仕様 UT_CONFIG / UT_CSV / UT_STUB → 3節・9項目 ← 単体テスト結果
 └─ 外部テスト仕様 TS_IMPORT / TS_OUTPUT        → 9節・29項目 ← 外部テスト結果

外部テスト仕様 TS_IMPORT
 ├─ 行数上限の境界 TV_LIMIT      → 観点表 → 項目表（E1-01〜03、06〜07）
 ├─ 必須列欠落時の保護 TV_FAULT  → 観点表 → 項目表（E1-04）
 ├─ 起動と終了コード TV_BATCH    → 観点表 → 項目表（E1-05）
 ├─ 入力ファイル TV_INPUT        → 観点表 → 項目表（E1-08〜10）
 ├─ CSV の内容 TV_CONTENT        → 観点表 → 項目表（E1-11〜17）
 ├─ INI と最小上限 TV_INI        → 観点表 → 項目表（E1-18〜23）
 └─ MATLAB 経由 TV_BACKEND       → 観点表 → 項目表（E1-24）

外部テスト仕様 TS_OUTPUT
 ├─ 直前の処理と更新 TV_STATE    → 観点表 → 項目表（E2-01〜02）
 └─ 出力先の権限 TV_DEST         → 観点表 → 項目表（E2-03〜05）
```

### 2つの表を同じ項目から作る

[items.md](docs/items.md) に `test` を1項目につき1件だけ記述します。次は `TC_ROWS_1000` の抜粋です。

```text
:checks: TS_IMPORT
:covers: TV_LIMIT
:case_no: E1-02
:row_count: 1000
:prior_output: なし
:input_note: 上限は1,000行。必須3列を備えた CSV を取り込む。
:stimulus: [[input_conditions()]]
:exp_exit: 0
:exp_stdout: count=1000 backend=stub
:exp_stderr: 空
:exp_json: 入力と一致（1000件）
```

各節に2つの `needtable` を置き、同じ機能と節を指定して No. 順に並べます。たとえば [取込コマンドの実行](docs/features/import.md) の最初の節では、どちらも `matrix.select(TS_IMPORT,TV_LIMIT)` を使います。

各節の見出しの下に **テスト目的** と **テスト内容** が並びます。目的は [rationale.py](docs/rationale.py) の `PURPOSES` に節 ID ごとに書き、内容には各機能ページの観点 need の本文を使います。

- **観点表（星取り表）** の左2列は観点と値、以降は項目 No. ごとの列と右端の「補足」です。横に読むとその値を選んだ項目、縦に読むとその項目の条件が分かります。○ は値の選択を表し、合否は結果ページで確認します。狭い画面では左2列を固定して補足まで横に送れます。
- **直下の項目表** は「No.」「入力・条件」「期待値」の2段見出しです。「入力・条件」には節の観点ごとの列と「その他の差分」があり、「期待値」には観測点ごとの列があります。狭い画面では No. を左端に固定します。

### 共通設定と項目ごとの差分

各項目表の「共通設定」から[トップページの共通設定](docs/index.md#共通設定)に移動できます。正常な信号1件、上限1,000行、既存出力なしを基準とし、同じ入力は「—」で示します。「なし」「空」「0」は値として読みます。期待値はすべて表示します。

| No. | 入力行数 | 既存出力 | その他の差分 |
| --- | --- | --- | --- |
| E1-02 | 1000 | — | — |
| E1-07 | 1000 | 5件 | — |

[case_defaults.py](docs/case_defaults.py) の `DEFAULTS` を共通設定の説明と項目表の両方で参照します。節の観点列に収まらない変更だけを項目 ID で指定します。たとえば E1-04 は「CSV列」と「既存出力」に加え、`EXTRA_DELTAS` に「データ10行」を記録します。照合時は「—」を共通値に戻して項目の観点値と比較します。自動テスト用の入力ファイルと共通設定の一致も[テスト](tests/test_expectations.py)で確認します。

[review_tables.py](docs/review_tables.py) がビルド時に `review-matrix` の行を各節の `PLAN` から作り、抽出した項目の選択値と一致する交点だけに ○ を置きます。項目を削っても予定した値の行は残り、○ が一つもない行は薄い黄色で示します。項目が0件の節にも観点と値が残ります。項目表（`review-items`）では見出しセルを結合し、No. に項目詳細へのリンクを付けます。ビルド済みの静的 HTML に見出しが組み込まれるため、ブラウザでの表の再構成や行の転記は不要です。

両表の元データは同じテスト項目です。項目詳細では `input_conditions()` が同じ値から「入力行数＝1000、既存出力＝なし。」を組み立て、末尾に `input_note` を続けます。観点値を変更すると両表と項目詳細に反映されます。

### 期待値の各列を自動テストに対応させる

項目表の「期待値」の下には、機能ごとに次の列が並びます。[matrix.py](docs/matrix.py) の `EXPECTATIONS` が必須の観測点と列順を定義します。手順や判定の補足には既存の `steps` と `criterion` を使います。

| テスト仕様 | 期待値の列 | 項目のフィールド（左から順に） |
| --- | --- | --- |
| U1 設定 | 入力パス、出力パス、上限（整数）、バックエンド、例外 | `exp_input`、`exp_output`、`exp_limit`、`exp_backend`、`exp_error` |
| U2 CSV | 読取結果、例外 | `exp_rows`、`exp_error` |
| U3 スタブ | count、signals | `exp_count`、`exp_signals` |
| E1 取込・E2 出力 | 終了コード、標準出力、標準エラー、出力 JSON | `exp_exit`、`exp_stdout`、`exp_stderr`、`exp_json` |

たとえば **E1-02** の `test_TC_ROWS_1000` は、別プロセスで取込を実行し、終了コード、標準出力の1行、標準エラーの有無、出力ファイルを確認します。[test_tool.py](tests/test_tool.py) の `assert_observations` は、メソッド名から得た `TC_ROWS_1000` で原稿を引き、実測と期待値のキーが一致することを確認してから各値を照合します。項目の追加時は `test_<項目ID>` を用意し、対応する観測点をすべて渡してください。

- **出力**　標準出力は末尾の改行を除いて比較し、標準エラーはコロンの前のエラー名を比較します。OS エラーはメッセージの言語やパスに依存しないよう、先頭のエラー番号を `ENOENT`（入力なし）、`EACCES`（アクセス拒否）などの名前に変換します。「空」は出力がないことを検証します。
- **ファイル・配列**　「入力と一致」は JSON の件数と入力順の全信号（必須3列のみ）を含むオブジェクト全体、または CSV 読取結果の全行を比較します。「未作成」は出力ファイルが存在しないことを確認し、「バイト単位で保持」は実行前後のファイルのバイト列を比較します。テストが実データの一致を確認してから、件数や照合結果を表の値に対応付けます。
- **例外**　「なし」は正常に戻ること、「対象外」は例外のため戻り値が得られないことを表します。未記入とは区別します。
- **連続実行**　E2-02 の終了コードは `1 → 0`、出力 JSON は `バイト単位で保持 → 入力と一致（3件）` です。各欄で前後の実行順をそろえます。Windows バッチの E1-05 は正常から異常へ進みます。

テストは Sphinx のビルド前にも動作します。標準ライブラリだけで実装した `read_expectations` はこのサンプルの MyST 書式に限定し、行頭の ```` ```{test} タイトル ```` から閉じるフェンスまでの `:id:` と `:exp_*:` を各1行で読み取ります。複数行や動的な期待値を使う場合は読み取り処理も変更してください。

### 抜けと食い違いをどこで見つけるか

| 問題 | 検出方法 |
| --- | --- |
| 必須の組み合わせに項目がない、または別の組み合わせが重複している | 計画の組み合わせと各節の割り当てを比較 |
| 観点表は 1,000行なのに、項目詳細の条件に 999行と手書きされている | 観点値と補足から組み立てた条件を `stimulus` と照合 |
| 観測点の不足・余分、2回実行する項目で片方の期待値が欠落 | 監査と「観測点別の期待値に不備がある項目」で検出 |
| 実測の値違い・観測点の照合漏れ | [期待値のテスト](tests/test_expectations.py)で標準出力の改変、実行順の逆転、欄や照合の欠落を再現 |
| 表の列指定や絞り込みに誤りがある、または出力時に No. や選択値が入れ替わった | [HTML 照合](docs/check_tables.py)で節内の表の順序、2段見出し、No. の一致を確認し、列名・全セルを計画と `needs.json` に照合 |

両表を同じ項目から生成しても、元の項目で選んだ値が正しいとは限りません。補足文や期待値の意味、実際のテストコードがその入力を使っているかはレビューで確認します。[照合テスト](tests/test_tables.py)では ○ の欠落や移動、項目 No. や結合セルのずれを再現します。

### どの組み合わせを必須にするか

[matrix.py](docs/matrix.py) の `AXES` に観点名と選択肢、`PLAN` に要求・機能・節ごとの必須の組み合わせを定義します。星取り表には、その節の必須の組み合わせに登場する値を初出順に並べます。項目 No. は計画に書きません。

- BOM の有無と必須列の有無は独立なので、2×2 の全4通りを `product` で列挙します。
- 行数境界は5通りです。999行と1,000行では新規作成と既存5件の全置換をそれぞれ確認し、1,001行では既存5件の保持を検証します。
- CSV の内容は、ヘッダーのみなら0行、空セルは列別に1行ずつ、Name の重複は2行と、差が現れる最小の入力を組み合わせます。INI では上限1のときに1行と2行の両方を試します。
- 出力フォルダがない場合は、親に作成権限があれば新規作成、なければ未作成となります。既存フォルダへの書き込み拒否では、置換前のファイルがそのまま残ることを確認します。

**空行がなくても組み合わせが抜ける場合があります。** たとえば E1-02 を削っても、1,000行は E1-07、既存出力なしは E1-01 に ○ が残ります。監査では節ごとに選択値の組み合わせを数えて計画と比較します。項目を削っても計画は残ります。行数だけが一致していても、同じ組み合わせの重複で別の組み合わせの不足を埋めることはできません。

### なぜこの組み合わせを選び、ほかを省いたか

各節の星取り表の前に **選定理由** を示します。省略した組み合わせとその理由は、最初の観点の該当行にある **補足** に表示します。たとえば「行数上限の境界」で 1,001行と既存出力なしを組み合わせた項目がないのは、行数超過を出力フォルダの作成前に判定するためです。E1-03 では超過と既存5件の保持を同時に確認できます。先に出力を作成する仕様に変われば、この省略を見直します。

省略理由は監査と同じ `DECISIONS` を参照します。個別の注意点は `ROW_NOTES` に「節 ID、観点のフィールド名、値」をキーとして追加します。たとえば `("TV_LIMIT", "prior_output", "5件")` の行には、超過時に既存 JSON のバイト列まで照合する旨を記載しています。注意点だけを書いても省略理由としては集計されません。

[rationale.py](docs/rationale.py) の `DECISIONS` に、節の ID をキーとして判断を記録します。選定が自明なら `why` は省略できます。省略候補がなく選定理由も不要な節は登録しなくて構いません。

```python
# DECISIONS の記入例。組み合わせの値は PLAN の axes と同じ順で書く。
"TV_LIMIT": Decision(
    why="上限超過では既存データを誤って消す不具合も検出したい。",
    omitted=(
        Omission(cases=(("1001", "なし"),),
                 reason="行数判定が保存より先なので、既存5件のある E1-03 で代表する。"),
    ),
),
```

- **候補の範囲**　各節の星取り表に並ぶ値を掛け合わせます。カタログ全体の直積は使いません。条件が両立しない組み合わせも、理由を共有できるものは一つの `Omission` にまとめられます。
- **省略理由の監査**　候補から `PLAN` の必須分を引いた残りに、空白以外の理由が1件ずつ必要です。理由の欠落・重複、必須との衝突、範囲外の指定は CLI と網羅性ページの「省略理由に不備がある観点」に出ます。理由の妥当性や、節の候補に含めるべき値はレビューで判断します。
- **必須項目の監査**　必須項目を削ると従来どおり「組み合わせに不足」が出ます。理由を記入しても不足は消えません。省略を取りやめるときは、その組み合わせを `omitted` から外し、`PLAN` と項目、テストコードに追加して結果を再取得します。

同梱例は候補69通り、必須38通り、理由付き省略31通りです。省略は実行結果の「未実施」と区別します。たとえば MATLAB の項目は環境がなくても必須のままです。`python -m unittest discover -s tests -p test_audit.py -k omission -v` で理由の欠落や矛盾を再現できます。

## 仕様の未網羅を見つける

ビルドした「トレーサビリティと網羅性」の先頭で全体の結論を確認し、続く「外部テスト項目がない仕様」で未網羅の仕様を確認します。監査は次の3つを独立して集計します。

| 確認対象 | 分母 | 充足する直接リンク | 同梱例 |
| --- | --- | --- | --- |
| **仕様** | すべての仕様 | 外部テスト項目 → 仕様 | 2/2 |
| 要求 | すべての要求 | 外部テスト項目 → 要求 | 1/1 |
| 設計 | `design_test: required` の設計 | 単体または外部テスト項目 → 設計 | 1/1 |

[再実行の項目](docs/items.md)は、同じ確認で要求と復帰仕様の両方を検証します。

```text
TC_RECOVER（外部テスト項目）
  ├─ checks   → TS_OUTPUT（外部テスト仕様）
  ├─ covers   → TV_STATE（状態遷移の観点）
  └─ verifies → REQ_CSV_IMP, SP_RECOVER（要求と復帰仕様）
```

`checks` と `covers` が同じテスト仕様に属し、`verifies` の全対象がその要求の本流にある項目だけを集計対象とします。テスト仕様の `targets`、単体テストから仕様へのリンク、親子関係を経由した間接リンクでは、外部テストの網羅を満たせません。**直接リンクがそろっても、テストの合否は別途判定します。**

### 設計レベルのテストを使う場面

ブラックボックステストだけで起動元、INI の配置、相対パス、設定値の型を組み合わせると、外部から試すパターンが増えてしまいます。そこで、外部テストでは利用者が観測できる入出力を確認し、内部の判断を切り分けたい箇所だけを設計レベルで追加検証します。仕様ごとの外部テストは引き続き必要です。

- **設定解決 `DS_CSV` は `required`**。単体テスト項目 `TC_INI` で `load_config` を直接呼び、INI 基準のパス解決と整数への変換を確認します。
- **出力更新 `DS_SAVE` は `optional`**。異常終了時の出力保持と復帰時の全置換を `TC_RECOVER` で外部から観測できるため、設計への直接リンクがなくても不足としては数えません。

すべての設計に `design_test` で要否、`test_reason` で判断の根拠を記録します。設計と実装の対応付けは要否にかかわらず必要です。

## テストを実行し、結果を取り込む

以降の `python` は使用する Python 3.11 以上のコマンドに読み替えます。

```sh
python -m unittest discover -s tests -p test_tool.py -v
```

上のコマンドはファイルを更新せずに [単体・外部テスト](tests/test_tool.py) を実行します。次のコマンドでは同じテストを再実行し、[結果原稿](docs/results.md) と [採用する実行条件](docs/run_scope.json) を**今回の記録で置き換えます**。履歴が必要な場合は先に旧版を保存してください。

```sh
python tests/record_results.py
python tests/record_results.py --check
```

[取込処理](tests/record_results.py)はテスト名の `TC_...` を項目 ID に対応付け、unittest の成功・失敗・エラー・スキップをそれぞれ `passed`、`failed`、`error`、`skipped` として記録します。`--check` はテストを再実行せず、記録済みのツール版・仕様版と現在のファイル内容を照合します。

| 同梱の Linux 実行記録 | 結果 | 実行した経路 |
| --- | --- | --- |
| 単体テスト | 9件合格 | Python の CSV 検証、INI、Python スタブ |
| 外部テスト | 27件合格 | 別プロセスで Python を直接起動し、入力、設定、境界値、権限、全置換、復帰を確認 |
| Windows バッチ固有のテスト | 1件未実施 | `TC_BATCH` は Windows でのみ引数と正常・異常の終了コードを検証 |
| MATLAB 経由のテスト | 1件未実施 | `TC_MATLAB` は PATH 上に MATLAB があれば `importSignals.m` を実行 |

Windows では外部テストが実際の `run.bat` を経由します。権限の3項目は POSIX の一般ユーザーで実行します。テスト用の一時ファイルやフォルダの権限を外し、実際のアクセス拒否を確認してから権限を復元します。Windows や root では未実施になります。

## 仕様書をビルドして監査する

ドキュメントのビルドには [requirements.txt](requirements.txt) で固定した Sphinx 8.2.3、Sphinx-Needs 6.3.0、MyST-Parser 4.0.1、Read the Docs テーマ（`sphinx-rtd-theme` 3.0.2）を使います。Windows のコマンドプロンプトでは先頭の2行を `py -3.11 -m venv .venv`、`.venv\Scripts\activate.bat` に置き換えます。

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tests/record_results.py --check
sphinx-build -E -a -W -b html docs _build/html
sphinx-build -E -a -W -b needs docs _build/needs
python docs/audit_cases.py _build/needs/needs.json --portable
python docs/check_tables.py _build/html
```

各コマンドの成功を確認してから次の手順に進みます。ビルド失敗時に古い JSON のまま監査しないでください。`_build/html/index.html` を開くと、要求から実装ファイル、テスト観点、項目、結果までたどれます。出力は10型・102件です。

- **環境に応じた監査**　`--portable` は、非 Windows のバッチ、MATLAB がない環境（`no-matlab`）の MATLAB テスト、POSIX 一般ユーザー以外（`no-posix-dac`）の権限3項目について、記録環境と一致する明示的なスキップだけを除外します。結果の欠落・版違い・重複・失敗や、ほかのスキップはエラーです。同梱の記録では終了コード 0 です。
- **全件監査**　`python docs/audit_cases.py _build/needs/needs.json` を実行します。同梱の記録では `TC_BATCH` と `TC_MATLAB` が未実施のため終了コード 1 です。HTML でも `TS_IMPORT` と `REQ_CSV_IMP` の未完を表示します。現在は1環境・1回分を判定するため、Windows 専用のバッチと POSIX 専用の権限テストを同時に全件合格にすることはできません。複数環境で完了を判定する場合は、採用する実行記録を項目ごとに指定する仕組みが必要です。
- **全テスト**　`python -m unittest discover -s tests -v` で、題材ツール、期待値の照合、監査、生成 HTML の検証をまとめて実行します。
- **監査自体のテスト**　`python -m unittest discover -s tests -p test_audit.py -v` で一時コピーの原稿を変更し、欠落や誤リンクが抽出表と CLI で検出されることを確認します。

## 型とリンク

| 項目 | need の型 | 子に記載するリンク | 親からの逆リンク |
| --- | --- | --- | --- |
| 要求 | `req` | 本流の起点 | — |
| 仕様 | `spec` | `specifies` → 要求 | `specifies_back` |
| 設計 | `design` | `designs` → 仕様 | `designs_back` |
| 実装 | `impl` | `implements` → 設計 | `implements_back` |
| 単体テスト仕様 | `unit_spec` | `targets` → 要求 | `targets_back` |
| 外部テスト仕様 | `external_spec` | `targets` → 要求 | `targets_back` |
| 観点グループ | `test_view` | `in_spec` → 所属テスト仕様 | `in_spec_back` |
| テスト項目 | `test` | `checks` → 所属テスト仕様 | `checks_back` |
| 同項目の観点 | `test` | `covers` → 同じ仕様内のテスト観点 | `covers_back` |
| 同項目の検証対象 | `test` | `verifies` → 同じ要求の本流にある要求・仕様・設計・実装（複数可） | `verifies_back` |
| 単体テスト結果 | `unit_result` | `records` → 単体のテスト項目 | `records_back` |
| 外部テスト結果 | `external_result` | `records` → 外部のテスト項目 | `records_back` |

たとえば `ER_ROWS_1000` から `records` で `TC_ROWS_1000` に戻って参照できます。項目の `checks` は外部テスト仕様 `TS_IMPORT`、`covers` は境界値観点 `TV_LIMIT`、`verifies` は入出力の仕様 `SP_CSV` を指します。逆リンクは Sphinx-Needs が生成します。

## 観点カタログ、適用表、完了の定義

[audit_cases.py](docs/audit_cases.py) の `VIEWS` は観点の語彙、`METHODS` は設計技法、`IMPLEMENTATIONS` は設計ごとの実装一覧です。[適用表と抽出表](docs/coverage.md)で予定と実績を比較します。予定は要求レビューで決め、項目を削っても予定が消えないようにします。

- **設計完了**　要求から実装までの本流と予定の4構成要素がそろい、各要求に計画した機能別の単体・外部テスト仕様があります。必須の観点グループと組み合わせに過不足・重複がなく、全仕様・全要求には外部テスト項目が、テスト必須の全設計には単体または外部テスト項目が、それぞれ直接リンクしています。観点の十分性と期待値の妥当性は人がレビューします。
- **実行完了・合格**　ツール版、仕様版、環境、実行回が一致する正しい種別の結果が各項目に1件ずつあり、すべて合格し、証跡も確認できた状態です。Python 経路の合格だけでは Windows バッチを確認したことにはなりません。

### 網羅性ページの読み方

ビルドした「トレーサビリティと網羅性」の先頭で、まず **未完の理由** を確認します。たとえば外部テストが全仕様に直接リンクしていても、実行できなかった項目があれば未完です。項目 No. は条件と期待値へ、結果のリンクはその回の実行記録へ移動します。結果がなく判定できない場合や、同じ条件の結果が重複した場合は、特定の結果を合格として採用しません。

網羅数は **直接リンクのある対象数／検証が必要な対象数** です。「内訳」から対象と項目の対応を、不足があれば件数のリンクから該当する対象を確認できます。先頭の「追跡例」では、異常終了後の再実行について、要求・仕様・外部テスト項目・実行結果を順に開けます。判定と集計には [CLI と同じ監査](docs/audit_cases.py) を使い、画面では環境による未実施も含めます。

### 監査で欠落を再現する

`python -m unittest discover -s tests -p test_tables.py -k unselected_value -v` は、一時コピーから BOM ありの U2-02 と U2-04 を取り除き、星取り表の「あり」行が空欄のまま残ることを確認します。

組み合わせの不足を試すには `python -m unittest discover -s tests -p test_audit.py -k missing_boundary_case -v` を実行します。一時コピーで E1-02 とその結果だけを削除し、監査が終了コード 1 で `TV_LIMIT 組み合わせ 不足 (1000, なし)` を返し、HTML の不足一覧にも該当する節が載ることを確認します。この検出に成功するとテスト自体は合格です。

`python -m unittest discover -s tests -p test_audit.py -k inventory_gaps -v` は、既存出力ありの1,000行、入力の読取不可、同名信号、上限1に対する2行、MATLAB、出力フォルダの作成不可を1件ずつ削り、6節すべての不足を CLI と HTML で確認します。

以下の欠落は個別の抽出表と CLI で区別できます。`python -m unittest discover -s tests -v` でそれぞれを再現できます。

| 一時コピーでの操作 | 検出される不備 | 対象 ID |
| --- | --- | --- |
| `TC_RECOVER` の `verifies` に要求だけ残す | 仕様が未網羅（仕様1/2、要求1/1） | `SP_RECOVER` |
| 同じ項目に復帰仕様だけ残す | 要求が未網羅（仕様2/2、要求0/1） | `REQ_CSV_IMP` |
| `TC_INI` の `verifies` に実装だけ残す | 要テスト設計に項目がない | `DS_CSV` |
| `DS_SAVE` を `optional` から `required` に変更 | 新たに必須となった設計だけが不足 | `DS_SAVE` |
| U2-02 の BOM を「なし」に変える | 「あり・3列」が不足、「なし・3列」が重複 | `TV_DOMAIN` |
| E2-01 と E2-02 および両結果を削除 | 観点があるのに項目がない | `TV_STATE` |
| 単体の項目 `TC_COL_VALID` の `:covers:` 行を削除 | 項目が観点に属していない | `TC_COL_VALID` |
| 復帰の観点 `TV_STATE` とその項目・結果を削除 | 必須の観点グループがない | `TS_OUTPUT` |

`covers` や `verifies` の未設定は、抽出表を生成できるよう監査段階でエラーにします。他のテスト仕様の観点や複数の観点を指す項目も、予定の充足に数えません。

## ファイル構成と取り込み方

```text
tool/                  run.bat、main.py、config.ini、signals.csv、両スタブ
docs/
├── conf.py            型、リンク、必須欄、親の制約
├── index.md           目次、共通設定、完了条件
├── spec.md            要求・仕様・設計・実装
├── features/          5機能のテスト仕様、各節の観点表と項目表
├── items.md           項目No.、観点値、条件、期待値、手順、合否基準
├── matrix.py          選択肢、組み合わせ計画、両表の共通抽出
├── case_defaults.py   共通設定、観点列以外の入力差分
├── rationale.py       目的、行ごとの補足、選定・省略理由と候補の集計
├── review_tables.py   星取り表、項目表の2段見出し、No. のリンク
├── _static/review.css Read the Docs テーマの表幅・折り返し・固定列
├── results.md         単体・外部テストの実行結果（自動生成）
├── run_scope.json     採用する実行条件（自動生成）
├── coverage.md        全体の判定、内訳と追跡、詳細監査
├── coverage_overview.py  監査結果から網羅数・未完理由と根拠へのリンクを生成
├── check_tables.py    生成した HTML の両表と項目データを照合
├── _templates/case.need  テスト項目の本文テンプレート
└── audit_cases.py      観点カタログ、適用表、HTML・CLI 共通の監査
tests/                 test_tool.py、test_expectations.py、record_results.py、test_audit.py、test_tables.py
deploy/                再公開スクリプトと systemd ユニット
reference/             先行調査時点の REPORT.md と要約版 index.html
```

1. 新規プロジェクトの場合は `docs/`、`tool/`、`tests/`、`requirements.txt` をコピーします。既存プロジェクトでは [conf.py](docs/conf.py) の型・リンク・スキーマを既存設定に統合します。同じ表示にするには `coverage_overview.py`、`review_tables.py` と `_static/review.css` をコピーし、テーマ・CSS 設定と `setup(app)` の動的関数・イベント登録を取り込みます。目次に本流・機能別仕様・項目・結果・網羅性の各ページを追加します。
2. 仕様を個別に検証できる単位で分け、外部テスト項目の `verifies` に直接検証する仕様と要求を記載します。各設計の要否と根拠、本流と実ファイルのリンク、`IMPLEMENTATIONS` を更新します。
3. 機能を追加する際は `matrix.py` に機能・節・必須の組み合わせを登録し、`rationale.py` に節の目的、`case_defaults.py` に共通値と必要な差分を記載します。`features/` の類似ページを複製して ID、列、抽出先を変更します。既存の節に項目を追加するだけなら、計画に必要な組み合わせを加え、`items.md` に機能内で一意の No. と値を記述します。表の行を追加する作業は不要です。
4. 自分のテスト項目と実行コードを対応付け、取込処理の版計算対象、監査の実行範囲、再現テストを自身の構成に合わせます。結果を再取得してからビルドと監査を実行します。

## Tailscale での常設配信（任意）

Linux の配信端末で systemd と Tailscale を使う例です。ローカルビルドだけならこの節は不要です。

公開 URL は `https://<配信端末のMagicDNS名>:8446/` です。実際の URL は配信端末で `tailscale serve status` を実行して確認します。スマートフォンなどの閲覧端末も同じ tailnet に接続し、TCP 8446 番への接続が許可されていることを確認してください。

```text
tailnet の端末
  → Tailscale Serve（HTTPS 8446、Funnel 無効）
  → 127.0.0.1:18376（systemd ユーザーサービス）
  → ~/.local/share/sphinx-needs-sample/current/（監査済みの HTML 一式）
```

[配信サービス](deploy/sphinx-needs-sample.service)はループバックだけで待ち受けます。再起動後の配信には `tailscaled` とユーザーサービスの自動起動が必要です。ログアウト中も配信する場合は `loginctl show-user "$USER" -p Linger` で `Linger=yes` を確認してください。[Tailscale Serve の永続設定](https://tailscale.com/docs/reference/tailscale-cli/serve#effects-of-rebooting-and-restarting)には `--bg` を使います。

### 再ビルドと再公開

配信端末でリポジトリ直下から実行します。初回は上記の手順で `.venv` を用意してください。

```sh
sh deploy/publish.sh --portable
```

[公開スクリプト](deploy/publish.sh)は新しい `release.*` ディレクトリに HTML と `needs.json` を生成します。上の例は記録環境に応じて監査します。全件合格を条件とするときは `--portable` を外します。記録の版照合、警告なしのビルド、指定した監査、配信する HTML の観点表と項目表の照合がすべて成功したときだけ `current` を差し替えます。再起動や Serve の再設定は不要です。通常の `_build/html` を更新しても配信中の版は変わりません。

配信には Sphinx が出力するツールのダウンロード用ファイル（`_downloads/`）、原稿のコピー（`_sources/`）、`needs.json` も含まれます。自身の資料に置き換える際は公開範囲を確認してください。旧版と失敗時の作業ディレクトリは残るので、整理する際は `readlink -f ~/.local/share/sphinx-needs-sample/current` で使用中の版を確認します。

### 停止

`tailscale serve status` で 8446 番の転送先が `127.0.0.1:18376` であることを確認し、この配信だけを止めます。他の配信も消える `serve reset` は使いません。

```sh
tailscale serve --bg --https=8446 http://127.0.0.1:18376 off &&
systemctl --user disable --now sphinx-needs-sample.service
tailscale serve status
```

### 停止後の再開・初回設置

初回設置時だけ、公開スクリプトを実行してから次の2行で systemd ユニットを登録します。既に登録済みの場合は省略します。

```sh
install -Dm 0644 deploy/sphinx-needs-sample.service ~/.config/systemd/user/sphinx-needs-sample.service
systemctl --user daemon-reload
```

`tailscale serve status` と `ss -ltn` で 8446 番と 18376 番が他の用途に使われていないことを確認してから再開します。

```sh
systemctl --user enable --now sphinx-needs-sample.service &&
tailscale serve --bg --https=8446 http://127.0.0.1:18376
systemctl --user is-active sphinx-needs-sample.service
tailscale serve status
```

表示された 8446 番の URL を開き、ページのタイトルが「Sphinx-Needs テスト仕様サンプル」であることを確認します。
