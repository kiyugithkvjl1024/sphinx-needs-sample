// 折り畳みの中を指すリンクでは、対象までの折り畳みを開いてから移動する。
function reveal() {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!target) return;
    const start = target.querySelector(":scope > details") || target;
    for (let box = start.closest("details"); box; box = box.parentElement.closest("details")) box.open = true;
    target.scrollIntoView();
}
addEventListener("DOMContentLoaded", reveal);
addEventListener("hashchange", reveal);
