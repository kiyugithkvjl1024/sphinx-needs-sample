// 全件表の絞り込み・並べ替え・CSV 出力と、1件を起点にした探索。
$(function () {
    // 報告書の項目表は実行結果が3列加わる。過去版の静的な表にも同じ読み方を適用する。
    if (document.querySelector('section[id^="report-"][id$="-cover"]')) {
        document.querySelector(".rst-content").classList.add("test-report");
        for (const list of document.querySelectorAll(".rst-content table:not(.need, .review-matrix)")) {
            if (!list.tHead || list.tHead.rows[0].cells.length < 3) continue;
            if (list.tHead.rows[0].cells[0].textContent.trim() === "観点") {
                list.classList.add("review-matrix", "NEEDS_TABLE");
            } else {
                list.classList.add("upstream-list");
            }
        }
    }
    // 狭い画面では各値に列名を添える。2段見出しの項目表は No. と下段の列名を使う。
    for (const list of document.querySelectorAll("table.upstream-list")) {
        const labels = Array.from(list.tHead.rows[0].cells, cell => cell.textContent.trim());
        if (list.classList.contains("report-items")) {
            labels.splice(1, labels.length - 1, ...Array.from(list.tHead.rows[1].cells, cell => cell.textContent.trim()));
        }
        for (const row of list.tBodies[0].rows) {
            for (const cell of row.cells) cell.dataset.label = labels[cell.cellIndex];
        }
        list.classList.add("labelled");
    }
    revealDetail();
    window.addEventListener("hashchange", revealDetail);
    const table = $("table.trace-matrix");
    if (table.length) setupLedger(table);
    if (document.getElementById("explore-data")) setupExplorer();
});

function openParents(target) {
    for (let box = target.closest("details"); box; box = box.parentElement.closest("details")) {
        box.open = true;
    }
}

function revealDetail() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target) return;
    // 個別の項目なら祖先だけ、節への参照ならその直下の折り畳みを開く。
    const section = target.matches("span") ? target.closest("section") : target;
    const detail = target.closest("details") || section?.querySelector(":scope > details:only-of-type");
    if (!detail) return;
    openParents(detail);
    if (target.id.startsWith("sec-") || target.id.endsWith("-common-settings") || ["common-settings", "expected-notation"].includes(target.id)) {
        const list = detail.querySelector("details");
        if (list) list.open = true;
    }
    target.scrollIntoView({block: "start"});
}

function setupLedger(table) {
    // 名前付きの表示条件。URL の ?priority=高 と ?view=action でも同じ条件を開ける。
    const views = [
        ["すべて", "", () => true],
        ["要処置", "?view=action", row => row.classList.contains("action")],
        ["優先度 高", "?priority=高", row => row.classList.contains("priority-high")],
        ["優先度 中", "?priority=中", row => row.classList.contains("priority-medium")],
        ["優先度 低", "?priority=低", row => row.classList.contains("priority-low")],
    ];
    const wanted = decodeURIComponent(location.search);
    let active = views.find(view => view[1] === wanted) || views[0];
    if (active[1]) openParents(table[0]);
    $.fn.dataTable.ext.search.push((settings, data, index) =>
        settings.nTable !== table[0] || active[2](settings.aoData[index].nTr));
    // 優先度は五十音ではなく、高・中・低の順に並べる。
    table.find("tbody tr").each((_, row) => {
        row.cells[2].dataset.order = "高中低".indexOf(row.cells[2].textContent.trim());
    });
    const grid = table.DataTable({
        dom: "Bfrti", paging: false, autoWidth: false, order: [],
        buttons: [{extend: "csvHtml5", text: "CSV を保存", bom: true, title: "traceability",
                   exportOptions: {format: {body: (data, row, column, cell) => {
                       // 画面用の導線を除き、セルの段落を区切って出力する。
                       const copy = cell.cloneNode(true);
                       copy.querySelectorAll("a[href*=explore]").forEach(link => link.remove());
                       return [...copy.querySelectorAll("p")].map(p => p.textContent.trim()).join(" / ");
                   }}}}],
        language: {
            search: "検索", info: "_TOTAL_件を表示", infoEmpty: "0件を表示",
            infoFiltered: "（全_MAX_件）", zeroRecords: "該当する仕様はない",
        },
    });
    const bar = $('<div class="view-buttons" role="group" aria-label="表示する仕様"></div>');
    for (const view of views) {
        $('<button type="button"></button>').text(view[0]).on("click", () => {
            active = view;
            history.replaceState(null, "", view[1] || location.pathname);
            update();
        }).appendTo(bar);
    }
    function update() {
        bar.children().each((index, button) => button.setAttribute("aria-pressed", views[index] === active));
        grid.draw();
    }
    table.closest(".dataTables_wrapper").prepend(bar);
    update();
}

function setupExplorer() {
    const needs = JSON.parse(document.getElementById("explore-data").textContent);
    const start = document.getElementById("explore-start");
    const range = document.getElementById("explore-range");
    const view = document.getElementById("explore-view");
    // テスト仕様は確認内容の定義、テスト結果は実行の記録として、領域を分ける。
    const areas = [
        ["", "", ["要求", "仕様", "設計", "実装"], cards],
        ["テスト仕様", "何を・どの観点で・何を期待して確認するか", ["テスト項目"], definitions],
        ["テスト結果", "いつ・どの版で実行し、どうだったか", ["テスト結果"], records],
    ];
    const kinds = areas.flatMap(area => area[2]);
    const down = {};
    for (const [id, need] of Object.entries(needs)) {
        for (const parent of need.up) (down[parent] = down[parent] || []).push(id);
    }
    for (const kind of kinds) {
        const group = element("optgroup");
        group.label = kind;
        for (const id of sorted(Object.keys(needs).filter(n => needs[n].kind === kind))) {
            group.append(new Option(`${needs[id].label}　${needs[id].title}`, id));
        }
        start.append(group);
    }

    function element(tag, text, className) {
        const node = document.createElement(tag);
        if (text) node.textContent = text;
        if (className) node.className = className;
        return node;
    }

    function link(text, href) {
        const node = element("a", text);
        node.href = href;
        return node;
    }

    function sorted(ids) {
        return ["要求", "仕様", "設計", "実装"].includes(needs[ids[0]]?.kind) ? ids
            : ids.sort((a, b) => needs[a].order.localeCompare(needs[b].order));
    }

    function walk(id, next) {
        const seen = new Set();
        let queue = [id];
        for (let depth = 0; queue.length && (range.value === "all" || depth < Number(range.value)); depth++) {
            queue = queue.flatMap(next).filter(found => found in needs && !seen.has(found) && seen.add(found));
        }
        return seen;
    }

    // 見出しの ID は起点の切り替え、「原文」は定義または記録そのものへのリンクにする。
    function heading(id) {
        const need = needs[id];
        const source = link("原文", need.url);
        source.setAttribute("aria-label", need.label + " の原文");
        const parts = [link(need.label, "#" + id), element("span", need.title)];
        if (need.note) parts.push(element("strong", need.note, "trace-issue"));
        return [...parts, source];
    }

    function list(ids, fill) {
        const node = element("ul");
        for (const id of ids) {
            const item = element("li");
            fill(item, id);
            if (id === start.value) item.setAttribute("aria-current", "true");
            node.append(item);
        }
        return node;
    }

    function cards(ids) {
        return list(ids, (item, id) => item.append(...heading(id)));
    }

    function details(rows) {
        const node = element("dl");
        for (const [name, value, className] of rows) node.append(element("dt", name), element("dd", value, className));
        return node;
    }

    function definitions(ids) {
        return list(ids, (item, id) => item.append(...heading(id), details([
            ["観点", needs[id].view], ["条件", needs[id].input], ["期待値", needs[id].expected],
        ])));
    }

    // 採用する結果は実行回・環境・版がすべて同じなので、結果ごとに繰り返さない。
    function records(ids) {
        const box = element("div");
        const {run, env, version} = needs[ids[0]];
        box.append(details([["実行", run], ["環境", env], ["版", version]]), list(ids, (item, id) => {
            const need = needs[id];
            item.append(...heading(id), details([
                ["判定", need.verdict, need.passed ? "" : "trace-issue"],
                ["鮮度", need.stale ? "要再確認　" + need.fresh : need.fresh, need.stale ? "trace-issue" : ""],
            ]));
        }));
        return box;
    }

    function draw() {
        const id = start.value;
        const found = new Set([...walk(id, n => needs[n].up), id, ...walk(id, n => down[n] || [])]);
        view.replaceChildren();
        const prefix = view.closest("section").querySelector("h2 .section-number")?.textContent.trim();
        let subsection = 0;
        for (const [title, description, tiers, render] of areas) {
            const area = element("section");
            for (const kind of tiers) {
                const ids = sorted([...found].filter(n => needs[n].kind === kind));
                if (!ids.length) continue;
                area.append(element("p", `${kind === "テスト結果" ? "実行の記録" : kind}　${ids.length}件`, "tier"), render(ids));
            }
            if (title === "テスト結果") {
                const missing = [...found].filter(n => needs[n].kind === "テスト項目" && !(down[n] || []).length);
                if (missing.length) {
                    area.append(element("p", "結果がない項目　" + missing.map(n => needs[n].label).join("、"), "trace-issue"));
                }
            }
            if (!area.children.length) continue;
            if (title) {
                area.className = title === "テスト仕様" ? "side-spec" : "side-result";
                const heading = element("h3", title);
                if (prefix) heading.prepend(element("span", `${prefix}${++subsection}. `, "section-number"));
                area.prepend(heading, element("p", description, "area-note"));
            }
            view.append(area);
        }
    }

    function fromHash() {
        const id = location.hash.slice(1);
        if (Object.hasOwn(needs, id)) openParents(view);
        start.value = Object.hasOwn(needs, id) ? id : "SP_ADD" in needs ? "SP_ADD" : Object.keys(needs)[0];
        draw();
    }
    start.addEventListener("change", () => { location.hash = start.value; });
    range.addEventListener("change", draw);
    window.addEventListener("hashchange", fromHash);
    fromHash();
}
