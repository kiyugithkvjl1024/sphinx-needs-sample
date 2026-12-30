---
orphan: true
---

# テスト報告書（ベース Ver eb8c5652eb20）

## 表紙

| 項目 | 内容 |
| --- | --- |
| 区分 | 現行版 |
| 土台のテスト仕様書 Ver | eb8c5652eb20 |
| テスト対象 Ver | 08863568b0bc |
| テスト方針 | 要求と仕様は、コマンドを操作する外部テストで確認する。桁数の境界は、式の検査だけを呼び出す単体テストで確認する。 |
| テスト範囲 | 式の編集、四則演算、履歴の追記、一括計算。単体テスト 3件、外部テスト 13件。組み合わせの省略 2件。 |
| 実行日時 | 2026-12-30 10:34+09:00 |
| 実行環境 | Linux、Python 3.11.15 |
| 結果 | 合格 16件、不合格 0件、実行エラー 0件、未実施 0件、対象外 0件 |

(report-eb8c5652eb20-common)=
## 共通設定

| 条件 | 共通値 | 備考 |
| --- | --- | --- |
| 左辺 | 8 |  |
| 演算 | 加算 |  |
| 右辺 | 2 |  |
| 操作前の履歴 | 0行 | 1行以上の項目では、1+1=2 の行を入れておく。 |

| 式のファイル | 中身と作り方 |
| --- | --- |
| 計算できる式だけ | 8+2<br>8-2<br>8\*2 |
| 途中に計算できない式 | 8+2<br>8+<br>8\*2 |

## U1　式の検査（単体テスト）

### 桁数の境界

**テスト目的**　左辺と右辺の桁数を別々に制限することを確認する。

**テスト内容**　4桁と5桁の整数を組み合わせた式を計算し、戻り値または例外を確認する。

#### 観点表

| 観点 | 値 | U1-01 | U1-02 | U1-03 | 補足 |
| --- | --- | --- | --- | --- | --- |
| 上限に対する桁数 | 両辺とも上限 | ○ |  |  |  |
|  | 左辺だけ超過 |  | ○ |  |  |
|  | 右辺だけ超過 |  |  | ○ |  |

**選定理由**　片側だけを超過させ、左右どちらの検査が漏れても検出できるようにする。上限ちょうどの式は、制限が厳しすぎないことの対照とする。

#### 項目表

| No. | 入力・条件 | 期待値 | 実行結果 |  |  |
| --- | --- | --- | --- | --- | --- |
|  | 式 | 戻り値／例外 | 結果 | 対象外の理由 | テスト対象 Ver |
| {need}`U1-01 <TC_DIGITS_MAX>` | 9999+9999 | 19998 | <a id="UR_DIGITS_MAX"></a>合格 | — | 08863568b0bc |
| {need}`U1-02 <TC_DIGITS_LEFT>` | 10000+2 | InvalidExpression | <a id="UR_DIGITS_LEFT"></a>合格 | — | 08863568b0bc |
| {need}`U1-03 <TC_DIGITS_RIGHT>` | 8+10000 | InvalidExpression | <a id="UR_DIGITS_RIGHT"></a>合格 | — | 08863568b0bc |

## E1　式の編集（外部テスト）

### 1字削除

**テスト目的**　式の末尾から1文字ずつ消えることを確認する。

**テスト内容**　表示が空・1文字・複数文字のときに1字削除を押し、画面の表示を確認する。

#### 観点表

| 観点 | 値 | E1-01 | E1-02 | E1-03 | E1-04 | 補足 |
| --- | --- | --- | --- | --- | --- | --- |
| 削除前の表示 | 空 | ○ |  |  |  |  |
|  | 1文字 |  | ○ |  |  |  |
|  | 複数文字 |  |  | ○ | ○ |  |
| 削除回数 | 1回 | ○ | ○ | ○ |  |  |
|  | 2回 |  |  |  | ○ | 削除前の表示「空・1文字」との組み合わせを省略。1回目で空になり、2回目は空からの1回と同じになる。 |

**選定理由**　削除前の3状態を選ぶ。2回目も末尾の1文字だけが消えることを判別できるように、2回後も「8」が残る式を使う。

#### 項目表

**共通の期待値**　操作後の履歴　0行 ／ 終了コード　0

| No. | 入力・条件 | 期待値 | 実行結果 |  |  |
| --- | --- | --- | --- | --- | --- |
|  | 操作列 | 画面の表示 | 結果 | 対象外の理由 | テスト対象 Ver |
| {need}`E1-01 <TC_BACK_EMPTY>` | ⌫ | 空 | <a id="ER_BACK_EMPTY"></a>合格 | — | 08863568b0bc |
| {need}`E1-02 <TC_BACK_ONE>` | 8⌫ | 空 | <a id="ER_BACK_ONE"></a>合格 | — | 08863568b0bc |
| {need}`E1-03 <TC_BACK_LAST>` | 8+2⌫ | 8+ | <a id="ER_BACK_LAST"></a>合格 | — | 08863568b0bc |
| {need}`E1-04 <TC_BACK_TWICE>` | 8+2⌫⌫ | 8 | <a id="ER_BACK_TWICE"></a>合格 | — | 08863568b0bc |

## E2　計算（外部テスト）

式の不備は計算の前に検査され、演算の種類と右辺の値に左右されない。このため、計算できない式は節を分ける。

### 四則演算と除数

**テスト目的**　演算子に応じた結果を表示し、計算できた式だけを履歴に残すことを確認する。

**テスト内容**　履歴が1行ある状態で計算し、画面の表示と操作後の履歴を確認する。

#### 観点表

| 観点 | 値 | E2-01 | E2-02 | E2-03 | E2-04 | E2-05 | 補足 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 演算 | 加算 | ○ |  |  |  |  |  |
|  | 減算 |  | ○ |  |  |  | 逆順では符号が反転する。 |
|  | 乗算 |  |  | ○ |  |  |  |
|  | 除算 |  |  |  | ○ | ○ | 逆順では0.25になる。 |
| 右辺 | 2 | ○ | ○ | ○ | ○ |  |  |
|  | 0 |  |  |  |  | ○ | 演算「加算・減算・乗算」との組み合わせを省略。0を特別に扱うのは除算だけである。 |

**選定理由**　左右に異なる値を置き、減算と除算で左右が入れ替わる不具合を検出できるようにする。右辺0は、計算できない境界として除算だけに加える。

#### 項目表

**共通の条件**　{ref}`共通設定 <report-eb8c5652eb20-common>` ／ 操作前の履歴　1行

**共通の期待値**　終了コード　0

| No. | 入力・条件 |  | 期待値 |  | 実行結果 |  |  |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | 演算 | 右辺 | 画面の表示 | 操作後の履歴 | 結果 | 対象外の理由 | テスト対象 Ver |
| {need}`E2-01 <TC_ADD>` | — | — | 10 | 2行 | <a id="ER_ADD"></a>合格 | — | 08863568b0bc |
| {need}`E2-02 <TC_SUB>` | 減算 | — | 6 | 2行 | <a id="ER_SUB"></a>合格 | — | 08863568b0bc |
| {need}`E2-03 <TC_MUL>` | 乗算 | — | 16 | 2行 | <a id="ER_MUL"></a>合格 | — | 08863568b0bc |
| {need}`E2-04 <TC_DIV>` | 除算 | — | 4 | 2行 | <a id="ER_DIV"></a>合格 | — | 08863568b0bc |
| {need}`E2-05 <TC_DIV_ZERO>` | 除算 | 0 | DivisionByZero | 1行 | <a id="ER_DIV_ZERO"></a>合格 | — | 08863568b0bc |

### 計算できない式

**テスト目的**　計算できない式を履歴に残さず、エラーを表示することを確認する。

**テスト内容**　不備のある式で計算を指示し、画面の表示と操作後の履歴を確認する。

#### 観点表

| 観点 | 値 | E2-06 | E2-07 | 補足 |
| --- | --- | --- | --- | --- |
| 式の不備 | 右辺の欠落 | ○ |  |  |
|  | 桁数の超過 |  | ○ |  |

**選定理由**　桁数の境界は単体テスト（U1）で確認し、画面では不備の種類ごとの代表に絞る。

#### 項目表

**共通の条件**　操作前の履歴　1行

**共通の期待値**　操作後の履歴　1行 ／ 終了コード　0

| No. | 入力・条件 | 期待値 | 実行結果 |  |  |
| --- | --- | --- | --- | --- | --- |
|  | 式 | 画面の表示 | 結果 | 対象外の理由 | テスト対象 Ver |
| {need}`E2-06 <TC_NO_RIGHT>` | 8+ | InvalidExpression | <a id="ER_NO_RIGHT"></a>合格 | — | 08863568b0bc |
| {need}`E2-07 <TC_TOO_LONG>` | 10000+2 | InvalidExpression | <a id="ER_TOO_LONG"></a>合格 | — | 08863568b0bc |

## E3　一括計算（外部テスト）

1行ごとの計算は E2 と同じ処理を通る。このため、演算と不備の種類は組み合わせない。

### 計算できない式の混在

**テスト目的**　計算できない式があっても残りを計算し、結果を式の順に表示することを確認する。

**テスト内容**　3行のファイルを1回で計算し、式ごとの表示と操作後の履歴を確認する。

#### 観点表

| 観点 | 値 | E3-01 | E3-02 | 補足 |
| --- | --- | --- | --- | --- |
| 計算できない式の位置 | なし | ○ |  |  |
|  | 途中 |  | ○ |  |

**選定理由**　前後に計算できる式を置き、途中で止まる不具合と、結果の行がずれる不具合を検出できるようにする。

#### 項目表

**共通の条件**　{ref}`共通設定 <report-eb8c5652eb20-common>`

**共通の期待値**　終了コード　0

| No. | 入力・条件 | 期待値 |  | 実行結果 |  |  |
| --- | --- | --- | --- | --- | --- | --- |
|  | 式のファイル | 式ごとの表示（ファイルの順） | 操作後の履歴 | 結果 | 対象外の理由 | テスト対象 Ver |
| {need}`E3-01 <TC_FILE_ALL>` | 計算できる式だけ | 10、6、16 | 3行 | <a id="ER_FILE_ALL"></a>合格 | — | 08863568b0bc |
| {need}`E3-02 <TC_FILE_INVALID>` | 途中に計算できない式 | 10、InvalidExpression、16 | 2行 | <a id="ER_FILE_INVALID"></a>合格 | — | 08863568b0bc |

## 関連文書

- {doc}`テスト報告書の一覧 <report>`
- {doc}`テスト仕様書（現行版） <index>`

```{unit_result} 合格
:id: UR_DIGITS_MAX
:records: TC_DIGITS_MAX
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{unit_result} 合格
:id: UR_DIGITS_LEFT
:records: TC_DIGITS_LEFT
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{unit_result} 合格
:id: UR_DIGITS_RIGHT
:records: TC_DIGITS_RIGHT
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_BACK_EMPTY
:records: TC_BACK_EMPTY
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_BACK_ONE
:records: TC_BACK_ONE
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_BACK_LAST
:records: TC_BACK_LAST
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_BACK_TWICE
:records: TC_BACK_TWICE
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_ADD
:records: TC_ADD
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_SUB
:records: TC_SUB
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_MUL
:records: TC_MUL
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_DIV
:records: TC_DIV
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_DIV_ZERO
:records: TC_DIV_ZERO
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_NO_RIGHT
:records: TC_NO_RIGHT
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_TOO_LONG
:records: TC_TOO_LONG
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_FILE_ALL
:records: TC_FILE_ALL
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```

```{external_result} 合格
:id: ER_FILE_INVALID
:records: TC_FILE_INVALID
:verdict: passed
:spec_rev: eb8c5652eb20
:tool_ver: 08863568b0bc
:hide:
```
