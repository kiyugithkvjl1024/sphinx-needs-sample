// 全件表の絞り込み・並べ替え・CSV 出力と、1件を起点にした探索。
$(function () {
    const table = $("table.trace-matrix");
    if (table.length) setupLedger(table);
    if (document.getElementById("explore-data")) setupExplorer();
});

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
    const kinds = ["要求", "仕様", "設計", "実装", "テスト項目"];
    const down = {};
    for (const [id, need] of Object.entries(needs)) {
        for (const parent of need.up) (down[parent] = down[parent] || []).push(id);
    }
    for (const kind of kinds) {
        const group = document.createElement("optgroup");
        group.label = kind;
        for (const [id, need] of Object.entries(needs)) {
            if (need.kind === kind) group.append(new Option(`${need.label}　${need.title}`, id));
        }
        start.append(group);
    }

    function walk(id, next) {
        const seen = new Set();
        let queue = [id];
        for (let depth = 0; queue.length && (range.value === "all" || depth < Number(range.value)); depth++) {
            queue = queue.flatMap(next).filter(found => found in needs && !seen.has(found) && seen.add(found));
        }
        return seen;
    }

    function chip(id) {
        const need = needs[id];
        const item = document.createElement("li");
        const center = document.createElement("a");
        center.href = "#" + id;
        center.textContent = need.label;
        const title = document.createElement("span");
        title.textContent = need.title;
        const source = document.createElement("a");
        source.href = need.url;
        source.textContent = "原文";
        source.setAttribute("aria-label", need.label + " の原文");
        item.append(center, title);
        if (need.note) {
            const note = document.createElement(need.result ? "a" : "span");
            if (need.result) note.href = need.result;
            if (need.state !== "passed") note.className = "trace-issue";
            note.textContent = need.note;
            item.append(note);
        }
        item.append(source);
        if (id === start.value) item.setAttribute("aria-current", "true");
        return item;
    }

    function draw() {
        const id = start.value;
        const found = new Set([...walk(id, n => needs[n].up), id, ...walk(id, n => down[n] || [])]);
        view.replaceChildren();
        for (const kind of kinds) {
            const ids = [...found].filter(n => needs[n].kind === kind)
                .sort((a, b) => needs[a].label.localeCompare(needs[b].label));
            if (!ids.length) continue;
            const heading = document.createElement("p");
            heading.className = "tier";
            heading.textContent = `${kind}　${ids.length}件`;
            const list = document.createElement("ul");
            list.append(...ids.map(chip));
            view.append(heading, list);
        }
    }

    function fromHash() {
        const id = location.hash.slice(1);
        start.value = id in needs ? id : "SP_ADD" in needs ? "SP_ADD" : Object.keys(needs)[0];
        draw();
    }
    start.addEventListener("change", () => { location.hash = start.value; });
    range.addEventListener("change", draw);
    window.addEventListener("hashchange", fromHash);
    fromHash();
}
