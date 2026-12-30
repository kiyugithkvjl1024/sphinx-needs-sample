"""ビルドした HTML をブラウザで開き、ビルドと監査では分からない表示と操作を確かめる。

python -m pip install playwright==1.66.1
python -m playwright install chromium
python docs/browser.py _build/html [画像の保存先]

Chrome か Edge が入っていれば、2行目は省ける。画像は、折り畳みをすべて開いた状態で保存する。
指摘があれば終了コード1で終わる。
"""

from pathlib import Path
import sys
from urllib.parse import urlsplit
from urllib.request import url2pathname

from playwright.sync_api import Error, sync_playwright

# 画面の幅と高さ。狭い画面では、表だけが横に動き、ページは動かないことを確かめる。
SIZES = {1440: 900, 390: 844}
GENERATED = {"genindex.html", "search.html", "permalink.html"}

# 開いた直後は、折り畳みの見出しだけが見える。
CLOSED = """() => {
    const main = document.querySelector("[itemprop=articleBody]");
    const outside = [...main.querySelectorAll("p, li, table, pre")]
        .find(node => !node.closest("details") && node.checkVisibility());
    return [
        main.querySelector("details[open]") && "最初から開いている折り畳みがある",
        outside && `折り畳みの外に本文がある ${outside.innerText.trim().slice(0, 20)}`,
    ].filter(Boolean);
}"""

# すべて開いた状態で、見出しと表の中身、横のはみ出しを調べる。
OPENED = """() => {
    const main = document.querySelector("[itemprop=articleBody]"), root = document.documentElement;
    const issues = [];
    const name = summary => {
        const title = summary.cloneNode(true);
        for (const mark of title.querySelectorAll(".section-number, .headerlink")) mark.remove();
        return title.textContent.trim().replace(/^[A-Z][A-Z0-9_-]*　/, "");
    };
    const names = [...main.querySelectorAll("summary")].map(name);
    names.forEach((text, index) => {
        if (index && text === names[index - 1]) issues.push(`同じ名前の見出しが続く ${text}`);
    });
    for (const table of main.querySelectorAll("table")) {
        const rows = [...table.tBodies].flatMap(body => [...body.rows]).map(row => [...row.cells]);
        const texts = rows.map(row => row.map(cell => cell.innerText.trim()));
        const fold = table.closest("details"), box = table.parentElement;
        const report = text => issues.push(`${text} ${fold ? name(fold.querySelector("summary")) : "折り畳みの外"}`);
        if (!rows.length) report("行のない表");
        if (texts.some(row => !row.join(""))) report("空の行がある表");
        if (rows.length && table.matches(".cases")) {
            if (texts.some(row => row.includes("") || row.includes("未記入"))) report("空のセルがある項目表");
            // 期待値が1列だけの節では、主な観測点を残すために同じ値の列を許す。
            const outputs = rows[0].filter(cell => cell.matches(".expected")).length;
            const compared = outputs > 1 ? ".input, .expected" : ".input";
            const fixed = rows[0].some((cell, index) => cell.matches(compared)
                && rows.length > 1 && new Set(texts.map(row => row[index])).size === 1);
            if (fixed) report("全行が同じ値の列がある項目表");
        }
        const scrolls = ["auto", "scroll"].includes(getComputedStyle(box).overflowX);
        if (box.scrollWidth > box.clientWidth && !scrolls) report("横に送れない表");
    }
    if (root.scrollWidth > root.clientWidth) {
        const wide = [...main.querySelectorAll("*")].find(node => !node.closest(".wy-table-responsive")
            && node.getBoundingClientRect().right > root.clientWidth + 1);
        issues.push(`ページが横にはみ出す ${wide ? wide.outerHTML.slice(0, 80) : ""}`);
    }
    return issues;
}"""

# ページを開いたときの移動と、ページ内の移動のどちらでも、リンク先までの折り畳みが開き、画面の上端に出る。
FOLLOW = """async ids => {
    const missing = ids.filter(id => !document.getElementById(id)), closed = [];
    const move = id => new Promise(done => {
        for (const box of document.querySelectorAll("details")) box.open = false;
        history.replaceState(null, "", location.pathname);
        addEventListener("hashchange", () => setTimeout(done), {once: true});
        location.hash = id;
    });
    const arrived = id => {
        const target = document.getElementById(id), root = document.documentElement;
        const start = target.querySelector(":scope > details") || target;
        for (let box = start.closest("details"); box; box = box.parentElement.closest("details")) {
            if (!box.open) return false;
        }
        const top = target.getBoundingClientRect().top, atEnd = scrollY > root.scrollHeight - innerHeight - 2;
        return target.checkVisibility() && top > -20 && top < (atEnd ? innerHeight : 40);
    };
    for (const [index, id] of ids.entries()) {
        if (missing.includes(id)) continue;
        if (index) await move(id);
        if (!arrived(id)) closed.push(id);
    }
    return [
        missing.length && `リンク先がない ${missing.join(" ")}`,
        closed.length && `リンク先が画面に出ない ${closed.join(" ")}`,
    ].filter(Boolean);
}"""


def launch(playwright):
    """専用のブラウザがなければ、インストール済みの Chrome か Edge を使う。"""
    for options in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
        try:
            return playwright.chromium.launch(**options)
        except Error:
            continue
    raise SystemExit("ブラウザがない。python -m playwright install chromium を実行する")


def open_folds(page):
    """上から順に、キーボードだけで折り畳みを開く。"""
    issues = set()
    page.evaluate("for (const box of document.querySelectorAll('details')) box.open = false")
    for summary in page.query_selector_all("[itemprop=articleBody] summary"):
        summary.focus()
        page.keyboard.press("Enter")
        opened, reachable, outline = summary.evaluate(
            "node => [node.parentElement.open, node.tabIndex >= 0, getComputedStyle(node).outlineStyle]")
        if not (opened and reachable):
            issues.add("キーボードで開かない折り畳みがある")
        elif outline == "none":
            issues.add("フォーカスの位置が見えない折り畳みがある")
        summary.evaluate("node => { node.parentElement.open = true; }")
    return sorted(issues)


def main():
    site = Path(sys.argv[1]).resolve()
    pages = sorted(path for path in site.rglob("*.html") if path.name not in GENERATED)
    issues, targets, errors = [], {}, []
    with sync_playwright() as playwright:
        browser = launch(playwright)
        for width, height in SIZES.items():
            page = browser.new_page(viewport={"width": width, "height": height})
            page.on("pageerror", lambda error: errors.append(error.message))
            for path in pages:
                errors.clear()
                page.goto(path.as_uri())
                name = path.relative_to(site).as_posix()
                found = [*page.evaluate(CLOSED), *open_folds(page), *page.evaluate(OPENED), *errors]
                issues += [f"{width}px {name} {text}" for text in found]
                for link in page.query_selector_all("[itemprop=articleBody] a[href]"):
                    address = urlsplit(link.evaluate("node => node.href"))
                    if address.scheme == "file":
                        targets.setdefault(Path(url2pathname(address.path)), set()).add(address.fragment)
                if len(sys.argv) > 2:
                    image = Path(sys.argv[2]) / f"{width}-{name.replace('/', '-')}.png"
                    page.screenshot(path=image, full_page=True)
        for path, anchors in sorted(targets.items()):
            name, anchors = path.relative_to(site).as_posix(), sorted(anchors - {""})
            if not path.is_file():
                issues.append(f"リンク先がない {name}")
            elif anchors:
                page.goto("about:blank")
                # 読み込みの後にも、テーマの処理やフォントで高さが変わる。落ち着いてから位置を見る。
                page.goto(f"{path.as_uri()}#{anchors[0]}", wait_until="networkidle")
                issues += [f"{name} {text}" for text in page.evaluate(FOLLOW, anchors)]
        browser.close()
    links = sum(len(anchors) for anchors in targets.values())
    print("\n".join(issues or [f"指摘なし　{len(pages)}ページ、リンク先{links}か所、幅{'・'.join(map(str, SIZES))}px"]))
    return bool(issues)


if __name__ == "__main__":
    sys.exit(main())
