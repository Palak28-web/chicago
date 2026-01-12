
const tableStates = {};

function initTable(tableId, buttonId, visibleRows = 5) {
    tableStates[tableId] = {
        expanded: false,
        visibleRows: visibleRows,
        buttonId: buttonId
    };
    applyTableState(tableId);
}

function toggleTable(tableId) {
    tableStates[tableId].expanded = !tableStates[tableId].expanded;
    applyTableState(tableId);
}

function applyTableState(tableId) {
    const table = document.querySelector(`#${tableId} table tbody`);
    const rows = table.querySelectorAll("tr");
    const state = tableStates[tableId];
    const btn = document.getElementById(state.buttonId);

    rows.forEach((row, index) => {
        if (!state.expanded && index >= state.visibleRows) {
            row.style.display = "none";
        } else {
            row.style.display = "";
        }
    });

    btn.innerText = state.expanded ? "Show less" : "Show more data";
}
