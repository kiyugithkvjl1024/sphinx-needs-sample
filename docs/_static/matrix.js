// 横幅が足りないときだけ、同じ星取り表を観点別に並べ直す。
// ○ のない値も残す。元の表は印刷時、広い画面、JavaScript 無効時に使う。
function compactMatrix(table) {
    const list = document.createElement("div");
    list.className = "axis-tables";
    const headings = [...table.querySelectorAll("thead .case-link")];
    for (const axis of table.querySelectorAll("tbody .axis")) {
        const rows = [];
        let row = axis.parentElement;
        for (let i = 0; i < axis.rowSpan; i++, row = row.nextElementSibling) {
            rows.push({
                value: row.querySelector(".choice").textContent.trim(),
                marks: [...row.querySelectorAll(".selected, .blank")],
                note: row.querySelector(".row-note").textContent.trim(),
            });
        }
        const selected = headings.map((_, i) => i).filter(i =>
            rows.some(r => r.marks[i].classList.contains("selected")));
        const part = document.createElement("table");
        part.className = "docutils";
        const head = part.createTHead().insertRow();
        const label = document.createElement("th");
        label.textContent = axis.textContent.trim();
        head.append(label);
        for (const i of selected) head.append(headings[i].cloneNode(true));
        const body = part.createTBody();
        for (const {value, marks, note} of rows) {
            const line = body.insertRow();
            const choice = document.createElement("th");
            choice.scope = "row";
            choice.textContent = value;
            line.append(choice);
            for (const i of selected) line.append(marks[i].cloneNode(true));
            if (!line.querySelector(".selected")) line.className = "uncovered";
            if (note) {
                const cell = body.insertRow().insertCell();
                cell.colSpan = 1 + selected.length;
                cell.className = "axis-note";
                cell.textContent = "補足　" + value + "　" + note;
            }
        }
        list.append(part);
    }
    return list;
}

window.addEventListener("load", () => {
    for (const table of document.querySelectorAll("table.review-matrix")) {
        const container = table.closest(".needstable_wrapper");
        const compact = compactMatrix(table);
        compact.hidden = true;
        container.append(compact);
        let width;
        new ResizeObserver(() => {
            if (width === container.clientWidth) return;
            width = container.clientWidth;
            table.hidden = false;
            compact.hidden = true;
            if (table.scrollWidth > width + 1) {
                table.hidden = true;
                compact.hidden = false;
            }
        }).observe(container);
    }
});
