"""節の選定理由と、必須の組み合わせから外した候補の判断を管理する。"""

from collections import Counter
from dataclasses import dataclass
from itertools import product

from matrix import PLAN


@dataclass(frozen=True)
class Omission:
    cases: tuple[tuple[str, ...], ...]
    reason: str


@dataclass(frozen=True)
class Decision:
    why: str = ""
    omitted: tuple[Omission, ...] = ()


# 値は PLAN の axes 順。理由を共有できる候補だけをまとめて列挙する。
DECISIONS = {
    "TV_CONFIG": Decision(
        "相対パスなら、起動元を基準にしてしまう誤りを検出できます。絶対パスでは基準の違いが表れません。"
    ),
    "TV_DOMAIN": Decision(
        "BOM は先頭列の認識に影響します。末尾の Unit 列の欠落と切り分けるため、両方の有無を掛け合わせます。"
    ),
    "TV_STUB": Decision(
        "0件と1件では配列が消えたり単一のオブジェクトになったりするおそれがあります。複数件では並び順も確認します。",
        (Omission((
            ("0", "単一要素"), ("0", "複数要素"), ("1", "空配列"),
            ("1", "複数要素"), ("3", "空配列"), ("3", "単一要素"),
        ), "信号数は配列の長さから求めるため、件数と配列の形が食い違う入力は作れません。"),),
    ),
    "TV_LIMIT": Decision(
        "上限直前と上限一致では、新規作成と全置換の両方で境界の判定を確認します。"
        "上限超過では、既存データの破損も検出できる5件ありを選びます。",
        (Omission((("1001", "なし"),),
                  "行数超過は出力フォルダを作る前に判定します。既存出力の有無で判定が変わらないため、"
                  "E1-03 で超過の検出と既存5件の保持を確認します。"
                  "検証前に出力を作成する方式に変わったら、未作成を確認する項目を追加します。"),),
    ),
    "TV_FAULT": Decision(
        "行数超過と同時に起こすと、どちらのエラーで中断したかを切り分けにくいため、行数は上限内に固定します。"
    ),
    "TV_BATCH": Decision(
        "正常終了だけでは、バッチが常に 0 を返す誤りを見逃します。設定を変えて異常終了も同じ経路で確認します。"
    ),
    "TV_INPUT": Decision(
        "入力を開けない場合は既存出力の保護も確認します。拡張子の影響は、読み取れる内容を使い、新規作成で確かめます。",
        (
            Omission((("なし", "なし"), ("読取不可", "なし")),
                     "入力を開く段階で中断するため、出力処理に進みません。既存5件を置くと、誤って消す動作も検出できます。"),
            Omission((("異拡張子", "5件"),),
                     "拡張子は保存処理に渡りません。正常時の全置換は行数上限の節で確認します。"),
        ),
    ),
    "TV_CONTENT": Decision(
        "セルと列の扱いは1行で切り分けます。同名の信号をまとめる誤りを見つけるには、ほかの列が異なる2行が必要です。",
        (
            Omission((("ヘッダーのみ", "1"), ("ヘッダーのみ", "2"), ("Name重複", "0"), ("Name重複", "1")),
                     "ヘッダーのみならデータは0行です。Name の重複には少なくとも2行必要です。"),
            Omission(tuple(product(("Name空", "DataType空", "Unit空", "Comment列追加", "列順変更"), ("0", "2"))),
                     "0行ではセルの値や列の対応を出力で確認できません。各行を同じ規則で変換するため、2行目は省きます。"),
        ),
    ),
    "TV_INI": Decision(
        "上限1では、受理する1行と拒否する2行を比べ、最小の設定でも上限を含むことを確認します。",
        (Omission(tuple(product(("0", "-1", "ten", "INIなし"), ("2",))),
                  "設定の不備は CSV を読む前に検出するため、入力を2行に増やしても同じ設定エラーになります。"),),
    ),
    "TV_BACKEND": Decision(
        "1件の配列は MATLAB と JSON の変換で単一オブジェクトになりやすいため、この経路の代表に選びます。"
    ),
    "TV_STATE": Decision(
        "既存5件より少ない3件に置き換えると、以前のデータが末尾に残る不具合も検出できます。"
    ),
    "TV_DEST": Decision(
        "フォルダの作成と、作成済みフォルダへの書き込みでは、必要な権限と失敗する段階が異なります。",
        (
            Omission((("新規作成可", "5件"), ("新規作成不可", "5件")),
                     "まだ存在しない出力フォルダの中に、既存の JSON は置けません。"),
            Omission((("書込不可", "なし"),),
                     "置換前の一時ファイル作成で失敗します。既存5件を置いて、元のファイルに変更がないことも確認します。"),
        ),
    ),
}


def omission_review(section, decision):
    """星取り表に出す値の直積を母集団とし、項目の増減に左右されずに判定する。"""
    required = set(section.required)
    candidates = set(product(*(set(values) for values in zip(*section.required))))
    counts = Counter(case for group in decision.omitted for case in group.cases)
    explained = {case for group in decision.omitted if group.reason.strip() for case in group.cases}
    duplicates = {case for case, count in counts.items() if count > 1}
    optional = candidates - required
    issues = []
    for label, cases in [
        ("省略理由なし", optional - explained),
        ("必須と省略が重複", required & counts.keys()),
        ("範囲外の省略", counts.keys() - candidates),
        ("省略の重複", duplicates),
    ]:
        for case in sorted(cases):
            issues.append(f"{label} ({', '.join(case)})")
    return len(candidates), len((optional & explained) - duplicates), issues


def summary():
    total = required = explained = 0
    for features in PLAN.values():
        for feature in features.values():
            for vid, section in feature.sections.items():
                count, justified, _ = omission_review(section, DECISIONS.get(vid, Decision()))
                total += count
                required += len(section.required)
                explained += justified
    return (f"組み合わせ候補 {total} 通りのうち、必須 {required} 通り、"
            f"理由付き省略 {explained} 通り、理由未記入・重複 {total - required - explained} 通り")
