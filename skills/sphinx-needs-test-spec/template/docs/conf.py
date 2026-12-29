"""文書の種類・リンク・フィールドを定める。題材の値は testspec.toml に置く。"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render
from tables import CONDITIONS, EXPECTATIONS, common_settings

project = "電卓のテスト仕様書"
language = "ja"
extensions = ["myst_parser", "sphinx_needs"]
exclude_patterns = ["_build"]
myst_enable_extensions = ["substitution"]
myst_substitutions = {"common_settings": common_settings()}
html_theme = "sphinx_rtd_theme"
html_theme_options = {"navigation_depth": 2}
html_secnumber_suffix = ". "
html_show_copyright = False
html_show_sourcelink = False
html_static_path = ["_static"]
html_css_files = ["review.css"]
html_js_files = ["review.js"]

needs_build_json = True
needs_id_required = True
needs_role_need_template = "{title}"
needs_types = [
    dict(directive=kind, title=title, prefix=prefix, color="#e5eff6", style="node")
    for kind, title, prefix in [
        ("req", "要求", "REQ_"),
        ("spec", "仕様", "SP_"),
        ("design", "設計", "DS_"),
        ("impl", "実装", "IMP_"),
        ("unit_spec", "単体テスト仕様", "UT_"),
        ("external_spec", "外部テスト仕様", "TS_"),
        ("test_view", "観点", "TV_"),
        ("test", "テスト項目", "TC_"),
        ("unit_result", "単体テスト結果", "UR_"),
        ("external_result", "外部テスト結果", "ER_"),
        ("waiver", "省略・対象外の記録", "WV_"),
    ]
]
# 子から親へ張る。親から子への逆リンクは Sphinx-Needs が作る。
needs_extra_links = [
    dict(option="specifies", outgoing="対象要求", incoming="対応仕様"),
    dict(option="designs", outgoing="対象仕様", incoming="対応設計"),
    dict(option="implements", outgoing="対象設計", incoming="対応実装"),
    dict(option="targets", outgoing="対象要求", incoming="テスト仕様"),
    dict(option="in_spec", outgoing="テスト仕様", incoming="節"),
    dict(option="covers", outgoing="節", incoming="テスト項目"),
    dict(option="verifies", outgoing="検証対象", incoming="検証するテスト項目"),
    dict(option="records", outgoing="テスト項目", incoming="テスト結果"),
    dict(option="waives", outgoing="対象", incoming="省略・対象外"),
]
needs_extra_options = [
    "design_test", "test_reason",
    "purpose", "policy", "points", "combine", "notes", "reason",
    "case_no", "marks", *CONDITIONS, *EXPECTATIONS,
    "verdict", "spec_rev", "tool_ver",
    "omits", "risk", "alternative", "review_when", "approval",
]

setup = render.setup
