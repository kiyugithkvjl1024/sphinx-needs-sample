# Sphinx-Needsで車載テスト仕様を管理する

調査日 2026-12-21 ｜ MyST＋Sphinx-Needsを用いた仕様・設計の記述と検証を扱う。公開資料で確認した事実には出典を併記した。「推奨」「提案」「例」は本調査の設計判断であり、規格の指定書式ではない。

## 1. 結論

**再利用できる公開テンプレートはある。調査した範囲では、複数の独立した車載プロジェクトが共通採用する、定番のSphinx-Needs用テスト仕様書一式は確認できなかった。** 「テンプレートが存在しない」とまでは言えない。

- **書式を先に決めるなら**、[useblocksの実機向け手動ケース](https://github.com/useblocks/demo_park_assist/blob/29f6baf4824468a89084261e9573076b4b8d64b0/docs/test_cases.rst#L1-L34)と[S-COREの仕様ガイド](https://github.com/eclipse-score/process_description/blob/2d56850b67e9fc79ec46301ad8ee677845d2ebfb/process/process_areas/verification/guidance/verification_specification.rst#L35-L117)が近い。前者は人が実行できる書き方、後者は車載向けの入力・期待挙動・環境・追跡情報を参考にできる。
- **構造を決めるなら**、[XaCの例](https://x-as-code.useblocks.com/how-to-guides/testing/index.html)を起点に、要求／設計 → 検証目標 → ケースの3層を採用する。結果は対象版・環境・実行回ごとの別記録にする。観点の語彙、要求ごとの必須観点、観点内の必須項目を先に決める。
- **網羅性を判定するなら**、「テストが1件あるか」に加え、予定した集合と実際の集合を照合する。例えば99 msと101 msが合格しても、100 msちょうどが抜ければ未完とする。[第5節の実行例](#example)で再現できる。

判定範囲は提供元の公開ガイド、テンプレートと設定ファイル、公開GitHubの実装。部品の配布、具体的な利用、組織をまたぐ同一様式の採用を区別した。各例で型・リンク先・結果の生成元が異なることが上の判断の根拠である。非公開の顧客導入数、業界シェア、認証取得実績は未確認で、推測で補っていない。

## 2. 実例と流用できる範囲

| 出典・位置づけ | 原本で確認できた内容 | 今回の採否・限界 |
|---|---|---|
| useblocks公式 [Sphinx-Needsチュートリアル](https://github.com/useblocks/sphinx-needs/blob/f9797badab55e37f243205a8a9897d7d5da9f330/packages/sphinx-needs/docs/tutorial.rst)・[テンプレート一覧](https://github.com/useblocks/sphinx-needs/tree/f9797badab55e37f243205a8a9897d7d5da9f330/packages/sphinx-needs/docs/needs_templates) | 標準の `req/spec/impl/test`、テストの取り込み、タグ別集計を例示。`spec_template.need` は本文・状態・タグ・リンクの展開例。 | `test` という型と、車載ケースの必須欄が決まった帳票は別。確認した公式docsのテンプレート群には後者を見つけられなかった。 |
| useblocks [X as Codeのテスト管理](https://x-as-code.useblocks.com/how-to-guides/testing/index.html)・[運用指針](https://x-as-code.useblocks.com/faq/index.html) | `test-spec` の例で階乗の負数・ゼロ・正数を列挙し、GTestの `need_id`、`requirement`、`test_spec` をXMLに渡す。指針はビルド前の外部実行、宣言的な設定、用途ごとの型分離を推奨。 | 3層の参考。例の識別子はプロジェクト固有。今回の `test_spec` は独自定義で、XaCのハイフン表記と違う。 |
| useblocks [Spec Kit用Vモデル雛形](https://github.com/useblocks/spec-kit-preset-useblocks-vmodel/blob/20bcef2c27b5f6483654e5df172da07be8f7ae8b/templates/spec-template.rst#L93-L106)・[計画雛形](https://github.com/useblocks/spec-kit-preset-useblocks-vmodel/blob/20bcef2c27b5f6483654e5df172da07be8f7ae8b/templates/plan-template.rst#L89-L102) | 受入テストはユーザーストーリー、システムテストは仕様を `test.verifies` で参照する記入枠がある。 | 実在する配布用RST雛形。車載の環境・時系列や観点表は追加が必要。 |
| [ubCode設定ガイド](https://x-as-code.useblocks.com/tutorials/sphinx-needs-setup.html)・[公式デモのubproject.toml](https://github.com/useblocks/sphinx-needs-demo/blob/3c602bfedf710d2304d22a93049d7233bba93285/docs/ubproject.toml) | `needs.fields.test_type`、型 `test`、リンク `specs`、`runs` を定義。`tr_link('id', 'case_name')` で照合する設定例がある。 | ツール間で設定を共有する参考。IDと実行名が一致する運用を要する。[tr_linkの仕様](https://sphinx-test-reports.readthedocs.io/en/latest/functions.html)も参照。 |
| 公式デモ [ADAS SWE.4](https://github.com/useblocks/sphinx-needs-demo/blob/3c602bfedf710d2304d22a93049d7233bba93285/docs/automotive-adas/swe_4_unit_tests.rst)・[SYS.5](https://github.com/useblocks/sphinx-needs-demo/blob/3c602bfedf710d2304d22a93049d7233bba93285/docs/automotive-adas/sys_5_sys_quali_test.rst)・[コーヒーマシン](https://github.com/useblocks/sphinx-needs-demo/blob/3c602bfedf710d2304d22a93049d7233bba93285/docs/coffee-machine/testing.rst) | ADASは地域別期待値と複数要求への `links`、コーヒーマシンは `tags`、`specs`、目的・手順・期待結果を使用。 | 1つのデモ群でも様式が異なる。車載製品への量産採用の証拠には数えない。 |
| Eclipse S-CORE [process_descriptionのガイド](https://github.com/eclipse-score/process_description/blob/2d56850b67e9fc79ec46301ad8ee677845d2ebfb/process/process_areas/verification/guidance/verification_specification.rst)・[Verification Specification Template](https://github.com/eclipse-score/process_description/blob/2d56850b67e9fc79ec46301ad8ee677845d2ebfb/process/process_areas/verification/guidance/verification_templates.rst) | 一意のケースを仕様化し、複数環境・実行回でIDを維持する。C++、Rust、Pythonの記述例、部分／完全検証、複数の種別・導出技法、完全検証に追加で必要なケースを表す仕組みを示す。 | 目的や検証範囲、複数ケースの組合せを流用する。同資料では仕様とケースは密接で、独立した中間目標を必須とする根拠にはならない。 |
| S-CORE [docs-as-codeメタモデル](https://github.com/eclipse-score/docs-as-code/blob/6c41ed1bb0df9c0ee4d37faa6e919e4febcf1d28/src/extensions/score_metamodel/metamodel.yaml#L1006-L1047)・[リンク生成ガイド](https://github.com/eclipse-score/docs-as-code/blob/6c41ed1bb0df9c0ee4d37faa6e919e4febcf1d28/docs/how-to/test_to_doc_links.rst) | `testcase` はtest.xml由来。`test_type`、`derivation_technique`、`result`、`result_text`、対象への `fully_verifies/partially_verifies` は同YAMLでは任意。集計用 `mod_ver_report` は別型。 | プロセス上の記載要求とYAML単体で強制される項目を区別する。言語別対応にも差があり、ガイドの例だけから自動連携を仮定しない。 |
| S-CORE [配布 .need 一覧](https://github.com/eclipse-score/docs-as-code/tree/6c41ed1bb0df9c0ee4d37faa6e919e4febcf1d28/src/needs_templates)・[baselibsでの使用箇所](https://github.com/eclipse-score/baselibs/blob/0919f8c355c0c9c3b013eb394e3740d7fc3b0d65/docs/verification_report/module_verification_report.rst#L15-L35) | baselibsが `mod_ver_report` の `post_template` に `module_verification_report` を指定。未リンクの設計要素についても記述。 | 同一エコシステム内の利用を確認できるのは検証**報告**のテンプレート。ケースを埋めるフォームとは用途が異なる。 |
| [vtz/opensomeipの設定](https://github.com/vtz/opensomeip/blob/ef725e148455e6fed1e85fbcfcc711e52872bb09/docs/requirements/conf.py#L44-L103)・[要求実例](https://github.com/vtz/opensomeip/blob/ef725e148455e6fed1e85fbcfcc711e52872bb09/docs/requirements/implementation/message_header.rst#L32-L90)・[テスト注釈](https://github.com/vtz/opensomeip/blob/ef725e148455e6fed1e85fbcfcc711e52872bb09/docs/requirements/TRACEABILITY_GUIDE.md#L79-L105) | 設定には `test_case` と `tested_by`、要求文書には検証方法、テストコードのガイドには `@test_case` と `@tests` がある。 | 要求に検証意図を置く実プロジェクト例。設定と記述の確認に限定し、すべての注釈が自動集計されるとは判定しない。 |
| [Eclipse Hephaestusのubproject.toml](https://github.com/eclipse-hephaestus/hephaestus/blob/6933c816cc79db4e444bd09847280790fc5f43ce/ubproject.toml#L343-L365) | コードから生成する `test` が `arch` を `verifies` で参照し、逆リンクを確認する設定。 | 設計要素を直接検証する別例。リンクの存在だけでは観点別の充足や実行合格は判定できない。 |

## 3. 規格の項目をどこに置くか

左欄の箇条・項目は資料に基づく要約。右欄は**当プロジェクト向けの割当案**である。★は後掲の最小例にない拡張項目。ISOは公式書誌・公開目次と、詳細が読める第三者掲載資料を区別した。ISO 26262-8の第三者掲載箇所は検索結果の抜粋で照合し、直接の再取得はできなかった。正式な適合判断では契約上の適用版、テーラリング、規格原本を照合する。

| 規格・確認できた項目 | need／共通文書／証跡への割当案 |
|---|---|
| [ISO/IEC/IEEE 29119-3:2021](https://www.iso.org/standard/79429.html) [公開目次 §8.2](https://cdn.standards.iteh.ai/samples/79429/27623aa24dba41a2876884c0ec57f5d7/ISO-IEC-IEEE-29119-3-2021.pdf#page=4) テストモデルのID、目的、優先度、戦略の抜粋、モデル、追跡 | `test_spec.id/title/targets`、本文に分割根拠や状態図、★`priority/strategy_ref`。モデル全体を目標1行に押し込まず、共有モデルにリンクしてもよい。 |
| 同 [§8.3.2–8.3.3の詳細・第三者掲載](https://www.normsplash.com/Samples/BSI/178579133/BS-ISO-IEC-IEEE-29119-3-2021-en-2.pdf#page=2) 網羅項目のID・説明・優先度・追跡とケースを区別。ケースのID、目的、優先度、網羅項目への追跡、事前条件、入力、期待結果 | 予定は `PLAN`、実現は `test.checks + item`。ケースの `id/title`、★`priority`、`pre/stimulus/steps/expected`。網羅項目自体に独立した記述・優先度・版が必要なら★`coverage_item` を参照する。 |
| 同 [§8.4–8.10](https://cdn.standards.iteh.ai/samples/79429/27623aa24dba41a2876884c0ec57f5d7/ISO-IEC-IEEE-29119-3-2021.pdf#page=5) 手順の開始・実行順・他手順との関係・終了、データと環境の要件・準備、実測・判定・実行ログ | 単独実行は共通条件と `steps`。順序依存は★`procedure` に順番・初期化・後処理を集約。★データセット、環境定義、準備確認、実測値、ログは版付き参照。 |
| [IEEE 829-1998 §§5–7](https://people.eecs.ku.edu/~hossein/Teaching/Stds/829-1998.pdf#page=14) 設計・ケース・手順。§6.2はケース仕様ID、対象、入力、出力、環境、特別な手続き、ケース間依存 | 設計は `test_spec` と機能単位の合格基準。ケースは `id`、`checks → targets` と対象版、`stimulus/expected/pre/steps`、★`depends_on`。順序は別途指定する。 |
| [IEEE 829-2008 §§10–12](https://personalpages.bradley.edu/~young/CS390SP18old/IEEE_STD.pdf#page=68) レベル別の設計、ケース、手順。§11.2ではケースID、目的、入力、結果、環境、特別な手続き、依存を扱う。[IEEEの置換記録](https://standards.ieee.org/ieee/1187/3787/) | ★`level` と共通の対象版・文書履歴を追加。1998年版の7欄をそのまま2008年版と呼ばない。旧Excelとの対応付けに使う。 |
| [ISO 26262-8:2018](https://www.iso.org/standard/68390.html) §9.4.2.1–2 検証方法、ケースID、対象成果物の版、前提・構成、該当する環境条件、入力値と時系列、期待出力・許容範囲・時間挙動、合否基準。[第三者掲載の該当箇所](https://www.kekaoxing.com/wp-content/uploads/standard/ISO26262-2018/ISO-26262-8-2018.pdf#page=30) | `technique` は導出技法。検証方法は★`method` に分ける。`id`、共通の設計版・対象版、`pre`、`stimulus`、`expected`、`criterion`。環境・計測器・時間許容差・物理条件は適用箇所に具体値または参照を書く。 |
| [ISO 26262-6:2018](https://www.iso.org/standard/68388.html) §§9–11 ユニット、統合、組込みソフトウェアの検証。例として[表8の導出技法と採用理由の公開実例](https://public-docs.ferrocene.dev/main/certification/library/norm-mapping/iso-26262/iso-26262-6-method-tables.html)と[S-COREの方法一覧](https://eclipse-score.github.io/process_description/v2.2.4/process_areas/verification/guidance/verification_methods.html) | ★`level`、安全要求・設計への参照、`technique`、★選定理由と構造カバレッジの証拠。ASILは正本で参照する。観点が全部埋まっても構造カバレッジやASIL別の方法選択の根拠にはならない。 |
| Automotive SPICE 4.0 公開PAM [SWE.4](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=51)、[SWE.5](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=53)、[SWE.6](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=56) は検証対象、手段の仕様化・選択・実施・整合性と双方向追跡を扱う | 対象は順に詳細設計のユニット、アーキテクチャ・詳細設計、ソフトウェア要求。必要な層に `targets` を向け、★リリース範囲・回帰選択理由、結果からケースへの追跡、変更時の整合性確認を残す。 |
| 同 [08-60 検証手段、08-58 選択集合](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=131) と [03-50 実行データ](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=123) | 合否、開始・終了、中断・再開、技法、設備、順序を記載。共通条件とケース固有条件を分離し、★選択集合とログを別保存。これらの情報項目を1項目1文書とする必要はない、というのが本提案。 |

**MISRA/CERTの扱い（提案）**　規約ID・版・適用範囲を `rule` に一度だけ置く。ユニットの静的解析やレビューも検証手段に含む例がある（[SWE.4.BP1 注1・2](https://vda-qmc.de/wp-content/uploads/2023/12/Automotive-SPICE-PAM-v40.pdf#page=51)）。解析設定、対象コミット、診断、逸脱承認の証跡は規約側に結ぶ。障害時に何をするかという動作要求がある場合に動的試験を追加する。規約ごとに空の動的ケースを量産すると、未検証の分母を誤る。

## 4. 観点と目標の決め方

### 推奨は「観点カタログから選ぶ主観点＋要求ごとの適用表」

本提案では、観点は「何を見落としたくないか」、技法は「どうケースを導くか」、網羅項目は「具体的に何を押さえれば終わるか」と定義する。たとえば、無受信時間のしきい値が観点、境界値分析が技法、直前・一致・直後が網羅項目になる。

| 方法 | 根拠にした例 | 利点と弱点（評価） |
|---|---|---|
| 観点ごとにneedを作る | [XaCの型分離指針](https://x-as-code.useblocks.com/faq/index.html)を観点にも適用する案。XaC自身が全観点をneed化しているという意味ではない。 | 版・責任者・根拠・廃止を独立管理できる。小規模ではリンクが増え、全社的な「境界」1件への参照数からは要求ごとの充足が分からない。 |
| 自由タグ | [コーヒーマシンの複数タグ](https://github.com/useblocks/sphinx-needs-demo/blob/3c602bfedf710d2304d22a93049d7233bba93285/docs/coffee-machine/testing.rst#L21-L38) | 探索・横断検索向き。レベル、対象、観点を混ぜやすい。入力済みタグを数える方法では、誰も付けなかった観点を見逃す。 |
| 列挙値だけ | [Sphinx-Needsのスキーマ検証](https://sphinx-needs.readthedocs.io/en/6.3.0/schema/index.html)を使う案 | 誤記や未指定を防げる。一つでも有効な値を入れれば、必要な別の観点が欠けていても通る。 |
| **語彙を別定義し、主観点を列挙値で制約。必須集合を要求別に決定** | [S-COREの種別・技法と検証計画](https://github.com/eclipse-score/process_description/blob/2d56850b67e9fc79ec46301ad8ee677845d2ebfb/process/process_areas/verification/guidance/verification_specification.rst#L73-L101)、[29119-3の網羅項目とケースの区別](https://www.normsplash.com/Samples/BSI/178579133/BS-ISO-IEC-IEEE-29119-3-2021-en-2.pdf#page=2)から組み立てた提案 | 語彙と適用判断の正本を分け、差集合を計算できる。適用表のレビューは必要。観点の定義を改訂する責任者や履歴が必要になった時だけカタログをneed化する。 |

**要求レビューで先に決めること**　要求を採番したら、対象レベル・構成と検証手段を決め、下表を一巡する。採用した観点には有限の網羅項目を付け、対象外には理由と判断者を残す。未判断を対象外にしない。第5節の `VIEWS` は語彙の正本、`PLAN` は採用分だけを記した適用表である。本番では対象外・未判断も保持し、承認済み適用表から採用分を生成する。

| レビュー時の問い（提案） | 主観点の候補 | 終了を判定できる項目の例 |
|---|---|---|
| 有効範囲・無効範囲で応答が変わるか | `domain` | 有効な各同値クラス、予約値、範囲外、欠損。正常／異常は入力クラスの属性にする。 |
| 値や時刻に切替点があるか | `boundary` | 最小刻みを定めた直前・一致・直後。上下限がある場合は両端を分ける。 |
| 履歴やイベント順に依存するか | `state` | 許可遷移、禁止遷移、復帰。対象となる遷移表の行IDを使う。 |
| 複数条件や構成で挙動が変わるか | `interaction` | 決定表の対象列、または組合せの強度と制約を定めた組集合。 |
| 異常検出後に保護・縮退が必要か | `fault_response` | 故障モードごとの検出、保護出力、解除条件。 |
| 期限・周期・揺らぎを保証するか | `timing` | 起点・終点、負荷条件、最小／最大遅延、許容差。しきい値論理の単体試験と実機遅延の測定を分ける。 |
| セキュリティ上の具体的な動作要求があるか | `security_behavior` | 許可・拒否、入力破損、再送等の要求別シナリオ。規約遵守そのものは第3節の規約に結ぶ。 |

### 目標の単位と完了条件（提案）

1. **単位**　同じ対象、検証レベル、構成、主観点、終了条件でまとめてレビューできる範囲を1目標にする。値ごとに目標を増やさない。例はレベル・構成を一つに固定し、要求×主観点を一意とした。同じ観点でもHILとSILで完了条件が違えばキーにレベル・構成を加える。
2. **設計完了**　適用表と対象要求が一致し、必須観点の各目標が存在し、予定項目をすべてケースに割り当て、誤リンク・意図しない重複がない。期待値の正しさ、十分な分割、対象外の妥当性は人がレビューする。
3. **実行完了と合格**　選択した構成ごとに全予定ケースの有効な結果を確認する。失敗は実行記録あり・不合格、実行エラーは要調査、スキップと証跡なしは未確認。全件合格と必要なレビュー・証跡確認がそろった時点を完了とする。例外承認は理由・期限・承認者を別管理し、合格へ上書きしない。
4. **指標**　目標配置率は「配置済み必須ペア数 ÷ 承認済み要求×観点ペア数」、項目充足率は「ケースのある予定項目数 ÷ 予定項目数」、実行合格率は「対象版で合格した予定ケース・構成の組数 ÷ 選択された全組数」。欠落・重複は別掲し、分母ゼロは未定義とする。例で `TC_AT` を削ると目標配置は2/2でも項目は3/4に落ちる。

<a id="example"></a>

## 5. コピペ用テンプレートと網羅性チェック

以下は当調査で作成した架空の1機能。空ディレクトリに下記4ファイルを配置する。実行結果の `run.json` は任意。既存設定に移す際は、既存の型・リンクを残して統合する。例の `req` はテスト対象の要求に限定した。設計 `spec` を直接検証するなら型を追加し、親型の許可リストと集計対象、適用表を同時に拡張する。

検証環境は Sphinx 8.2.3、Sphinx-Needs 6.3.0、MyST-Parser 4.0.1。コピー範囲を明確にするため `conf.py` を選んだ。[6.3.0の型・追加項目・リンク設定](https://sphinx-needs.readthedocs.io/en/6.3.0/configuration.html)、[スキーマ](https://sphinx-needs.readthedocs.io/en/6.3.0/schema/index.html)、[テンプレート](https://sphinx-needs.readthedocs.io/en/6.3.0/directives/need.html#template)、[フィルタ関数](https://sphinx-needs.readthedocs.io/en/6.3.0/filter.html#filter-function)、[needtable](https://sphinx-needs.readthedocs.io/en/6.3.0/directives/needtable.html)、[JSON出力](https://sphinx-needs.readthedocs.io/en/6.3.0/builders.html)を使用する。他版や上記デモのTOMLと組み合わせた互換性は未確認。

### 5.1 `conf.py` で型・必須・列挙値・リンク先を検証

子から親へ `test.checks → test_spec.targets → req` と記述する。逆方向の `targets_back` と `checks_back` は表から参照する。この小例はケースごとに主目標を一つに限定する。

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_cases import VIEWS, METHODS

project = "通信監視のテスト仕様"
language = "ja"
extensions = ["myst_parser", "sphinx_needs"]
exclude_patterns = ["_build"]
needs_template_folder = "_templates"
needs_build_json = True
needs_id_required = True
needs_types = [
    dict(directive=k, title=t, prefix=p, color=c, style="node")
    for k, t, p, c in [
        ("req", "要求", "REQ_", "#DCEFFD"),
        ("test_spec", "テスト目標", "TS_", "#E6F1DE"),
        ("test", "テストケース", "TC_", "#F8EBDD"),
    ]
]
case_fields = ["item", "pre", "stimulus", "steps", "expected", "criterion"]
needs_extra_options = ["viewpoint", "technique", *case_fields]
needs_extra_links = [
    dict(option="targets", incoming="テスト目標", outgoing="対象要求"),
    dict(option="checks", incoming="ケース", outgoing="対象目標"),
]

def rule(kind, link, parent, fields):
    return {
        "id": "check-" + kind, "severity": "violation",
        "message": "項目の値、親の型、リンク数を確認してください",
        "select": {"properties": {"type": {"const": kind}}},
        "validate": {
            "local": {
                "required": [link, *fields],
                "properties": {link: {"minItems": 1, "maxItems": 1}, **fields},
            },
            "network": {
                link: {"items": {"local": {"properties": {"type": {"const": parent}}}}}
            },
        },
    }

needs_schema_definitions = {"schemas": [
    rule("test_spec", "targets", "req", {
        "viewpoint": {"enum": list(VIEWS)}, "technique": {"enum": METHODS},
    }),
    rule("test", "checks", "test_spec", {k: {"minLength": 1} for k in case_fields}),
]}
```

### 5.2 `audit_cases.py` に観点カタログ、適用表、抽出処理を置く

`PLAN` のキーが漏れると評価対象自体が消えるため、要求ID集合と完全一致させる。予定と実績の差を調べる処理をHTMLとCIで共用する。実行記録は指定した1回だけを対象とし、範囲の不一致は全件未確認にする。

```python
import json
from pathlib import Path

VIEWS = {"boundary": "判定が切り替わる値とその前後", "state": "状態間の遷移と復帰"}
METHODS = ["boundary_value", "state_transition", "equivalence_partition"]
# 要求レビュー時に確定する。ケース一覧から逆算しない。
PLAN = {"REQ_RX": {"boundary": {"before", "at", "after"}, "state": {"recover"}}}
SCOPE = {"build": "ECU-R7", "basis": "B3", "env": "SIL-1", "run": "R42"}

def outcomes():
    path = Path(__file__).with_name("run.json")
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["results"] if data["scope"] == SCOPE else {}

def find(needs, results, **kwargs):
    mode = kwargs["arg1"]
    rows = {n["id"]: n for n in needs if n.get("is_need", True)}
    reqs = {i for i, n in rows.items() if n["type"] == "req"}
    if reqs != set(PLAN):
        raise ValueError(f"適用表と要求の差分 {reqs ^ set(PLAN)}")
    run = outcomes()
    for rid, plan in PLAN.items():
        if not plan or set(plan) - VIEWS.keys() or not all(plan.values()):
            raise ValueError(f"適用表が未確定 {rid}")
        specs = [n for n in rows.values()
                 if n["type"] == "test_spec" and rid in n["targets"]]
        views = [s["viewpoint"] for s in specs]
        bad_views = set(views) != set(plan) or len(views) != len(set(views))
        gap = bad_views
        cases = []
        for s in specs:
            group = [n for n in rows.values()
                     if n["type"] == "test" and s["id"] in n["checks"]]
            items = [c["item"] for c in group]
            mismatch = (set(items) != plan.get(s["viewpoint"], set())
                        or len(items) != len(set(items)))
            if mode == "items" and mismatch:
                results.append(s)
            gap |= mismatch
            cases.extend(group)
        if mode == "views" and bad_views:
            results.append(rows[rid])
        if mode == "open" and (gap or any(run.get(c["id"]) != "passed" for c in cases)):
            results.append(rows[rid])
        for c in cases:
            result = run.get(c["id"])
            if mode == "unknown" and result not in ("passed", "failed", "error"):
                results.append(c)
            if mode == "failed" and result in ("failed", "error"):
                results.append(c)

if __name__ == "__main__":
    doc = json.loads(Path("_build/html/needs.json").read_text(encoding="utf-8"))
    records = doc["versions"][doc["current_version"]]["needs"]
    pending = []
    find(records.values(), pending, arg1="open")
    if pending:
        raise SystemExit("未完 " + ", ".join(n["id"] for n in pending))
```

### 5.3 `_templates/case.need` で本文を展開

`_templates` ディレクトリを作る。各ケースの構造化された入力から本文を生成するので、同じ内容を本文に再入力する必要はない。実際の判定値は書かない。

```jinja
**目的**　{{ title }}

**前提・環境**　{{ pre }}

**入力・時系列**　{{ stimulus }}

**手順**　{{ steps }}

**期待結果**　{{ expected }}

**合否基準**　{{ criterion }}
```

### 5.4 `index.md` に1要求、2目標、4ケース、7つの抽出表を置く

最初の要求と最後の復帰ケースの間がテスト仕様。後半の7表がレビュー用の一覧になる。逆リンクの空判定は「ゼロ件」を、`find(views)` と `find(items)` は「一部だけ抜けた状態」も抽出する。各表は異なる切り口で同じ欠落を示すので、件数を単純合算しない。

````markdown
# 受信タイムアウト監視

共通条件は要求版 B3、対象 ECU-R7、環境 SIL-1（仮想時刻、分解能 1 ms）。
各ケースはリセット後に単独実行する。時刻の設定失敗時は中止し、環境を初期化して再実行する。

```{req} 最終正常受信から100 msでタイムアウトを通知する
:id: REQ_RX

正常フレームを受信すると経過時間を0に戻す。各評価で経過時間が
100 ms以上ならフラグをON、それ未満ならOFFとする。受信処理を評価より先に行う。
```

```{test_spec} しきい値の直前・一致・直後を識別する
:id: TS_LIMIT
:targets: REQ_RX
:viewpoint: boundary
:technique: boundary_value

受信を止め、1 ms刻みで切替点を挟む3点の出力を確認する。
```

```{test_spec} タイムアウト後の正常受信で復帰する
:id: TS_RECOVERY
:targets: REQ_RX
:viewpoint: state
:technique: state_transition

ONからOFFへの遷移を、再受信と同じ評価で確認する。
```

```{test} 直前では通知しない
:id: TC_BEFORE
:checks: TS_LIMIT
:item: before
:template: case
:pre: 共通条件で0 msに正常受信
:stimulus: 以後無受信で99 msまで進める
:steps: 99 msで評価しフラグを読む
:expected: OFF
:criterion: 指定時刻の評価直後に期待値と完全一致
```

```{test} しきい値と一致した評価で通知する
:id: TC_AT
:checks: TS_LIMIT
:item: at
:template: case
:pre: 共通条件で0 msに正常受信
:stimulus: 以後無受信で100 msまで進める
:steps: 100 msで評価しフラグを読む
:expected: ON
:criterion: 指定時刻の評価直後に期待値と完全一致
```

```{test} しきい値を過ぎても通知する
:id: TC_AFTER
:checks: TS_LIMIT
:item: after
:template: case
:pre: 共通条件で0 msに正常受信
:stimulus: 以後無受信で101 msまで進める
:steps: 101 msで評価しフラグを読む
:expected: ON
:criterion: 指定時刻の評価直後に期待値と完全一致
```

```{test} 正常受信と同じ評価で通知を解除する
:id: TC_RECOVER
:checks: TS_RECOVERY
:item: recover
:template: case
:pre: 共通条件で0 msに正常受信し以後100 msまで無受信
:stimulus: 101 msで正常フレームを1件受信
:steps: 100 msで評価し、101 msでは受信処理後に評価して両出力を記録
:expected: 100 msでON、101 msでOFF
:criterion: 2点とも各評価直後に期待値と完全一致
```

## 目標が一つもない要求

```{needtable}
:filter: type == "req" and not targets_back
:columns: id;title
```

## 必須観点の不足・余分・重複がある要求

```{needtable}
:filter-func: audit_cases.find(views)
:columns: id;title;targets_back
```

## ケースが一つもない目標

```{needtable}
:filter: type == "test_spec" and not checks_back
:columns: id;title;viewpoint
```

## 網羅項目の不足・余分・重複がある目標

```{needtable}
:filter-func: audit_cases.find(items)
:columns: id;targets;viewpoint;checks_back
```

## 未実行または有効な結果なし

```{needtable}
:filter-func: audit_cases.find(unknown)
:columns: id;checks;item
```

## 失敗または実行エラー

```{needtable}
:filter-func: audit_cases.find(failed)
:columns: id;checks;item
```

## 設計または実行が未完の要求

```{needtable}
:filter-func: audit_cases.find(open)
:columns: id;title
```
````

### 5.5 ビルドとCI判定

上記の版が利用可能な環境で、4ファイルを置いたディレクトリから実行する。以下の `&&` はビルド失敗時に古いJSONで合格判定しないために必要。結果ファイルだけ変えた場合も全体を再評価する。

```sh
python -m sphinx -E -a -W -b html . _build/html && python audit_cases.py
```

設計レビューだけなら前半まで実行し、`_build/html/index.html` を開く。表に行があるだけではビルドは失敗しない。後半は `_build/html/needs.json` を読み、未完要求があれば終了コード1を返す。**初回は実行結果がないため、前半成功・後半で「未完 REQ_RX」が正しい。**

全件合格を模擬する場合だけ、次のテスト用データを `run.json` として隣に置く。実CIの証跡に流用しない。

```json
{
  "scope": {"build": "ECU-R7", "basis": "B3", "env": "SIL-1", "run": "R42"},
  "results": {
    "TC_BEFORE": "passed", "TC_AT": "passed",
    "TC_AFTER": "passed", "TC_RECOVER": "passed"
  }
}
```

**実運用での結果取込案**　[XaCのGTest例](https://x-as-code.useblocks.com/how-to-guides/testing/index.html)のように安定したケースIDを結果へ出し、[Sphinx-Test-Reportsの結果取込](https://sphinx-test-reports.readthedocs.io/en/latest/directives/test_results.html)やCI側の変換処理を利用する。この例の入力は変換後のJSONで、JUnit XMLを直接解析しない。

1. CIの実行計画から、対象ソフトのビルド、要求・テスト仕様の基準版、構成・環境、採用する実行IDを決める。例の `SCOPE` は固定値。本番では結果ファイルとは独立した計画から取得する。仕様変更時は基準版を進め、過去の合格を失効させる。
2. XMLの識別子をケースIDに対応付ける。名前の部分一致は避ける。パラメータ、再試行、複数環境は別レコードで残し、対象外ID、重複ID、欠損、採用する再試行が曖昧な記録を変換段階で検出する。辞書化してからでは同じキーの上書きを検知できない。
3. 生XML、実測値、ログ、時刻、証跡URLを実行単位で保存する。手動試験は、実施者と確認者を含む実施記録から同じ形式へ変換する。仕様の `status` を結果で更新しない。

### 5.6 検証結果と機械判定の限界

掲載コードで一時ディレクトリごとにSphinxの警告エラー化ビルドを実行し、生成HTMLの抽出行、JSONのリンクと件数、CIの終了コードを照合した。表の結果はすべて模擬データによる。実機の試験成績ではない。

| 条件（各行独立。削除試験は残存ケースが合格） | 確認した結果 |
|---|---|
| 結果なし／全件合格／基準版だけB2 | 順に未確認4件・未完、未確認0件・合格、未確認4件・未完 |
| `TC_AFTER` がfailed、`TC_RECOVER` がskipped | 失敗表に前者、未確認表に後者。要求は未完 |
| `TC_AT` だけ削除／`at` を `before` に差し替え | 両方とも網羅項目の不一致に `TS_LIMIT`。ケースなしの表は空のまま |
| `TC_RECOVER` だけ削除 | ケースなしと網羅項目の不一致に `TS_RECOVERY` |
| `TS_RECOVERY` と配下ケースを削除 | 観点不一致に `REQ_RX`。目標ゼロ件の表は空のまま |
| ケースから要求へ誤リンク／観点の誤字／合否基準の欠落／適用表にない要求の追加 | 4条件ともビルド失敗。前3件はスキーマ、最後は適用表との照合で検出 |

限界は、①適用表自体の不足、②`item: at` と書きながら99 msを与える等の意味の誤り、③ログの信頼性、④レビュー・逸脱の承認状態を自動判定しないこと。目標・要求の不一致表は該当する親を返す。欠けたキーは対応する `PLAN` と子の一覧を比較する。構成別の複数実行や、同一項目を複数ケースで網羅する設計には集計キーを拡張する。最小例のCI合格だけで出荷を決めない。

## 6. 仮説への批判と修正版

| 当初案 | 判定と修正 |
|---|---|
| `req/spec → test_spec → test` の3層 | **条件付き採用**。目標が複数の具体項目を束ね、終了条件を持つ場合に有効。要求と設計は別IDで維持し、実際の検証対象へ結ぶ。実行結果と静的解析・レビュー証跡は別管理。ケースの言い換えだけの目標は増やさない。 |
| `normal/boundary/invalid/state/combination/error_guard/timing/security_rule` の単一enum | **分類軸を修正**。例えば「不正な長さのフレームを受けても監視タイマを更新しない」は不正入力・防御・時間にまたがる。主観点は目標に置き、入力の妥当性、故障モード、規約IDは別に記録する。複数目標の達成を主張するなら、目標ごとに入力と判定の対応を示す。 |
| 技法も単一enum | **語彙制約は採用**。この例は主技法一つで十分。実案件では状態遷移と境界値分析の併用があるため、技法を複数選択にするか、項目ごとに導出理由を持たせる。[S-COREの複数値の例](https://github.com/eclipse-score/process_description/blob/2d56850b67e9fc79ec46301ad8ee677845d2ebfb/process/process_areas/verification/guidance/verification_templates.rst#L32-L44)も参考になる。 |
| verdictはJUnit XML等から取り込む | **採用**。設計時の合否基準と実行後の判定を分離する。版・構成・実行回が一致しない結果、スキップ、結果なし、失敗を区別する。手動試験にも証跡経路を持つ。 |
| 本文を目的・事前条件・手順・期待結果・合否の5見出しに固定 | **6欄へ修正**。目的、前提・環境、入力・時系列、手順、期待結果、合否基準。版・設備・初期化・中断再開は共通条件を参照。合否基準には測定点、単位、許容差、判定の論理を書く。 |

**最初の導入単位**　既存Excelから、境界と復帰の両方がある1機能を選ぶ。既存IDを保持し、適用表だけを先にレビューする。ケース移行後に1件を意図的に除いて検出を確認し、最後に対象版を固定した実行結果を結ぶ。この順序なら、既存ケースに最初から含まれない観点もレビュー対象にできる。
