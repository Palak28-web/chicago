let expanded = false;

function applyTableState() {
    const rows = document.querySelectorAll("#table-container table tbody tr");
    const btn = document.getElementById("toggleTableBtn");

    rows.forEach((row, index) => {
        if (!expanded && index >= 5) {
            row.style.display = "none";
        } else {
            row.style.display = "";
        }
    });

    btn.innerText = expanded ? "Show less" : "Show more data";
}

function toggleTable() {
    expanded = !expanded;
    applyTableState();
}

// Initialize table on page load
window.onload = function () {
    expanded = false;
    applyTableState();
};