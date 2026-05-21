let categoryBarChart;
let dateLineChart;
let categoryPieChart;

const colors = ["#1769aa", "#2e7d32", "#c77d00", "#7b2cbf", "#d62828", "#008891", "#6c757d"];

function showMessage(text, type = "success") {
    const box = document.getElementById("message");
    box.textContent = text;
    box.className = `message ${type}`;
    window.setTimeout(() => {
        box.className = "message";
        box.textContent = "";
    }, 5000);
}

async function apiFetch(url, options = {}) {
    const response = await fetch(url, {
        headers: {"Content-Type": "application/json"},
        ...options,
    });
    if (!response.ok) {
        const errorPayload = await response.json().catch(() => ({}));
        const message = errorPayload.detail?.error_message || errorPayload.detail || response.statusText;
        throw new Error(typeof message === "string" ? message : JSON.stringify(message));
    }
    return response.json();
}

function numberValue(value) {
    return Number.parseFloat(value || 0);
}

function updateChart(existingChart, canvasId, type, labels, datasets, options = {}) {
    if (existingChart) {
        existingChart.destroy();
    }
    const context = document.getElementById(canvasId);
    return new Chart(context, {
        type,
        data: {labels, datasets},
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {legend: {display: type === "pie"}},
            scales: type === "pie" ? {} : {y: {beginAtZero: true}},
            ...options,
        },
    });
}

async function runEtl(sourceType) {
    const payload = sourceType === "csv"
        ? {source_name: "Sample CSV", source_type: "csv", source_path: "data/sample_data.csv"}
        : {source_name: "Sample JSON", source_type: "json", source_path: "data/sample_data.json"};

    try {
        const result = await apiFetch("/etl/run", {
            method: "POST",
            body: JSON.stringify(payload),
        });
        showMessage(`ETL completed: ${result.records_processed} records processed, ${result.records_failed} records skipped.`);
        await refreshDashboard();
    } catch (error) {
        showMessage(`ETL failed: ${error.message}`, "error");
    }
}

async function clearData() {
    try {
        await apiFetch("/data/clear", {method: "DELETE"});
        showMessage("Data cleared successfully.");
        await refreshDashboard();
    } catch (error) {
        showMessage(`Clear failed: ${error.message}`, "error");
    }
}

function renderRecords(records) {
    const body = document.getElementById("recordsTable");
    body.innerHTML = records.map(record => `
        <tr>
            <td>${record.event_date}</td>
            <td>${record.category}</td>
            <td>${numberValue(record.value).toFixed(2)}</td>
            <td>${record.description}</td>
        </tr>
    `).join("") || `<tr><td colspan="4">No processed records yet.</td></tr>`;
}

function renderLogs(logs) {
    const body = document.getElementById("logsTable");
    body.innerHTML = logs.map(log => `
        <tr>
            <td>${new Date(log.started_at).toLocaleString()}</td>
            <td>${log.status}</td>
            <td>${log.records_extracted}</td>
            <td>${log.records_processed}</td>
            <td>${log.records_failed}</td>
        </tr>
    `).join("") || `<tr><td colspan="5">No ETL logs yet.</td></tr>`;
}

async function refreshDashboard() {
    try {
        const [byCategory, byDate, records, logs] = await Promise.all([
            apiFetch("/analytics/by-category"),
            apiFetch("/analytics/by-date"),
            apiFetch("/data?limit=10"),
            apiFetch("/etl/logs?limit=10"),
        ]);

        const totalRecords = byCategory.reduce((sum, item) => sum + item.records_count, 0);
        const totalValue = byCategory.reduce((sum, item) => sum + numberValue(item.total_value), 0);
        const averageValue = totalRecords > 0 ? totalValue / totalRecords : 0;

        document.getElementById("kpiRecords").textContent = totalRecords;
        document.getElementById("kpiTotal").textContent = totalValue.toFixed(2);
        document.getElementById("kpiAverage").textContent = averageValue.toFixed(2);
        document.getElementById("kpiStatus").textContent = logs[0]?.status || "-";

        const categoryLabels = byCategory.map(item => item.category);
        categoryBarChart = updateChart(categoryBarChart, "categoryBarChart", "bar", categoryLabels, [{
            label: "Total value",
            data: byCategory.map(item => numberValue(item.total_value)),
            backgroundColor: colors,
        }]);

        dateLineChart = updateChart(dateLineChart, "dateLineChart", "line", byDate.map(item => item.date), [{
            label: "Total value",
            data: byDate.map(item => numberValue(item.total_value)),
            borderColor: "#1769aa",
            backgroundColor: "rgba(23, 105, 170, 0.16)",
            tension: 0.25,
            fill: true,
        }]);

        categoryPieChart = updateChart(categoryPieChart, "categoryPieChart", "pie", categoryLabels, [{
            label: "Records",
            data: byCategory.map(item => item.records_count),
            backgroundColor: colors,
        }]);

        renderRecords(records);
        renderLogs(logs);
    } catch (error) {
        showMessage(`Dashboard refresh failed: ${error.message}`, "error");
    }
}

document.getElementById("runCsvBtn").addEventListener("click", () => runEtl("csv"));
document.getElementById("runJsonBtn").addEventListener("click", () => runEtl("json"));
document.getElementById("refreshBtn").addEventListener("click", refreshDashboard);
document.getElementById("clearBtn").addEventListener("click", clearData);

refreshDashboard();
