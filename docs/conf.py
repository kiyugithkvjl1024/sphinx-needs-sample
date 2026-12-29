import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_cases import MAIN_TYPES, METHODS, PARENTS, SCOPE, VIEWS, WAIVER_FIELDS
from case_defaults import DEFAULTS
from matrix import AXES, EXPECTATION_FIELDS, input_conditions, expected_observations
from health import PRIORITIES
from rationale import omission_reason, summary

project = "四則演算モデル生成ツールのテスト仕様書"
language = "ja"
html_show_copyright = False
html_theme = "sphinx_rtd_theme"
html_theme_options = {"navigation_depth": 3}
html_secnumber_suffix = ". "
html_static_path = ["_static"]
html_css_files = ["review.css", "coverage.css"]
html_js_files = ["coverage.js"]
extensions = ["myst_parser", "sphinx_needs", "sphinx_design"]
myst_enable_extensions = ["substitution", "colon_fence"]
myst_substitutions = {
    "decision_summary": summary(),
    "defaults": DEFAULTS,
}
exclude_patterns = ["_build"]
needs_template_folder = "_templates"
# 記録の項目は本文に日本語の見出しで示すため、フィールド一覧を重ねて出さない。
needs_layouts = {"record": {"grid": "simple", "layout": {
    "head": ['**<<meta("title")>>** <<meta_id()>>'],
    "meta": ["<<meta_links_all()>>"],
}}}
needs_build_json = True
needs_id_required = True
needs_types = [
    dict(directive=kind, title=title, prefix=prefix, color=color, style="node")
    for kind, title, prefix, color in [
        ("req", "要求", "REQ_", "#DCEFFD"),
        ("spec", "仕様", "SP_", "#DCEFFD"),
        ("design", "設計", "DS_", "#DCEFFD"),
        ("impl", "実装", "IMP_", "#DCEFFD"),
        ("unit_spec", "単体テスト仕様", "UT_", "#E6F1DE"),
        ("external_spec", "外部テスト仕様", "TS_", "#E6F1DE"),
        ("test_view", "観点グループ", "TV_", "#E6F1DE"),
        ("test", "テスト項目", "TC_", "#F8EBDD"),
        ("unit_result", "単体テスト結果", "UR_", "#F1E5F5"),
        ("external_result", "外部テスト結果", "ER_", "#F1E5F5"),
        ("waiver", "省略・対象外の記録", "WV_", "#FFF1D6"),
    ]
]
case_fields = ["case_no", "input_note", "pre", "stimulus", "steps", "criterion"]
scope_fields = list(SCOPE)
needs_extra_options = [
    "priority", *WAIVER_FIELDS, "design_test", "test_reason", "viewpoint", "technique", *AXES, *EXPECTATION_FIELDS, *case_fields, *scope_fields, "verdict",
]
needs_extra_links = [
    # 本流だけを標準の links / links_back にも集め、一覧で前後の工程をたどる。
    dict(option="specifies", incoming="対応仕様", outgoing="対象要求", copy=True),
    dict(option="designs", incoming="対応設計", outgoing="対象仕様", copy=True),
    dict(option="implements", incoming="対応実装", outgoing="対象設計", copy=True),
    dict(option="targets", incoming="テスト仕様", outgoing="対象要求"),
    dict(option="in_spec", incoming="所属する観点", outgoing="所属テスト仕様"),
    dict(option="checks", incoming="所属するテスト項目", outgoing="所属テスト仕様"),
    dict(option="covers", incoming="対応テスト項目", outgoing="対応観点"),
    dict(option="verifies", incoming="検証するテスト項目", outgoing="検証対象"),
    dict(option="waives", incoming="省略・対象外の記録", outgoing="省略・対象外の対象"),
    dict(option="records", incoming="テスト結果", outgoing="対象テスト項目"),
]


def rule(kind, fields, extra_links=None):
    link, parent_types = PARENTS[kind]
    links = {link: parent_types, **(extra_links or {})}
    return {
        "id": "check-" + kind,
        "severity": "violation",
        "message": "項目の値、親の型、リンク数を確認する",
        "select": {"properties": {"type": {"const": kind}}},
        "validate": {
            "local": {
                "required": [link, *fields],
                "properties": {
                    link: {"minItems": 1} if kind == "design" else {"minItems": 1, "maxItems": 1},
                    **fields,
                },
            },
            "network": {
                link: {
                    "items": {"local": {"properties": {"type": {"enum": list(parent_types)}}}}
                }
                for link, parent_types in links.items()
            },
        },
    }


view_fields = {"viewpoint": {"enum": list(VIEWS)}, "technique": {"enum": METHODS}}
result_fields = {
    **{field: {"minLength": 1} for field in scope_fields},
    "verdict": {"enum": ["passed", "failed", "error", "skipped"]},
}
needs_schema_definitions = {"schemas": [
    rule("spec", {"priority": {"enum": list(PRIORITIES)}}),
    rule("design", {
        "design_test": {"enum": ["required", "optional"]},
        "test_reason": {"minLength": 1},
    }),
    rule("impl", {}),
    rule("unit_spec", {}),
    rule("external_spec", {}),
    rule("test_view", view_fields),
    # covers と verifies の欠落はビルド後の抽出表にも出せるよう、監査で必須判定する。
    rule("test", {field: {"minLength": 1} for field in case_fields}, {"verifies": MAIN_TYPES}),
    rule("unit_result", result_fields),
    rule("external_result", result_fields),
]}


# 監査結果から本文を作るページ。
GENERATED = ("coverage", "ledger", "changes", "explore")


def track_rationale(app, docname, source):
    # 理由の文面だけを編集した場合も、差分ビルドで該当ページを更新する。
    report = docname == "report" or docname.startswith("report_")
    if report:
        for dependency in ("items.md", "omissions.md", "case_defaults.py", "matrix.py", "run_scope.json"):
            app.env.note_dependency(dependency)
    if docname in GENERATED:
        for source in Path(app.srcdir).rglob("*.md"):
            name = source.relative_to(app.srcdir).as_posix()
            if name != docname + ".md":
                app.env.note_dependency(name)
        for source_file in ("audit_cases.py", "coverage_overview.py", "health.py", "changes.py",
                            "change_ledger.json", "run_scope.json", "matrix.py"):
            app.env.note_dependency(source_file)
        for source_file in Path(app.srcdir).parent.glob("tool/*.*"):
            app.env.note_dependency(str(source_file))
    if docname.startswith("features/") or docname in GENERATED or docname == "omissions" or report:
        app.env.note_dependency("rationale.py")
        app.env.note_dependency("viewpoints.py")
        app.env.note_dependency("review_tables.py")
    if docname.startswith("features/") or docname == "index":
        app.env.note_dependency("case_defaults.py")


def setup(app):
    from sphinx_needs.api import add_dynamic_function

    from coverage_overview import fill
    from review_tables import (
        assign_section_numbers,
        build_matrices,
        describe_sections,
        number_sections,
    )

    add_dynamic_function(app, input_conditions)
    add_dynamic_function(app, expected_observations)
    add_dynamic_function(app, omission_reason)
    app.connect("source-read", track_rationale)
    # Sphinx が標準の節番号を再計算した後で、文書別の番号を設定する。
    app.connect("env-get-updated", assign_section_numbers, priority=600)
    # 0件でも計画上の行を残せるよう、観点表だけは標準の表変換より先に処理する。
    app.connect("doctree-resolved", fill, priority=450)
    app.connect("doctree-resolved", build_matrices, priority=450)
    app.connect("doctree-resolved", describe_sections, priority=600)
    app.connect("doctree-resolved", number_sections, priority=650)
