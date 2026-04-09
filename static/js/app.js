const themeSelect = document.getElementById("themeSelect");
const storedTheme = localStorage.getItem("data-insight-theme") || "system";

function applyTheme(theme) {
    const resolvedTheme =
        theme === "system"
            ? (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
            : theme;
    document.documentElement.setAttribute("data-theme", resolvedTheme);
}

if (themeSelect) {
    themeSelect.value = storedTheme;
    applyTheme(storedTheme);

    themeSelect.addEventListener("change", (event) => {
        const nextTheme = event.target.value;
        localStorage.setItem("data-insight-theme", nextTheme);
        applyTheme(nextTheme);
    });

    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
        if ((localStorage.getItem("data-insight-theme") || "system") === "system") {
            applyTheme("system");
        }
    });
}

async function postForm(endpoint, formData) {
    const response = await fetch(endpoint, {
        method: "POST",
        body: formData
    });
    return response.json();
}

function renderQueryTables(tables) {
    const sections = [];
    Object.entries(tables || {}).forEach(([name, rows]) => {
        if (!rows.length) {
            return;
        }

        const columns = Object.keys(rows[0]);
        const header = columns.map((column) => `<th>${column}</th>`).join("");
        const body = rows
            .map((row) => {
                const cells = columns.map((column) => `<td>${row[column] ?? ""}</td>`).join("");
                return `<tr>${cells}</tr>`;
            })
            .join("");

        sections.push(`
            <section class="query-section">
                <h3>${name.replaceAll("_", " ")}</h3>
                <div class="table-wrap">
                    <table>
                        <thead><tr>${header}</tr></thead>
                        <tbody>${body}</tbody>
                    </table>
                </div>
            </section>
        `);
    });

    return sections.join("");
}

document.addEventListener("DOMContentLoaded", () => {
    const chartForm = document.getElementById("chartForm");
    const chartContainer = document.getElementById("chartContainer");
    const queryForm = document.getElementById("queryForm");
    const queryResult = document.getElementById("queryResult");

    if (chartForm && chartContainer && window.dashboardConfig) {
        chartForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            const payload = new FormData(chartForm);
            chartContainer.innerHTML = "<div class='empty-state'>Updating chart...</div>";

            try {
                const data = await postForm(window.dashboardConfig.chartEndpoint, payload);
                chartContainer.innerHTML = data.chart_html || "<div class='empty-state'>Unable to render chart.</div>";
            } catch (error) {
                chartContainer.innerHTML = "<div class='empty-state'>Chart update failed. Please try again.</div>";
            }
        });
    }

    if (queryForm && queryResult && window.dashboardConfig) {
        queryForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            const payload = new FormData(queryForm);
            queryResult.innerHTML = "Analyzing your question...";

            try {
                const data = await postForm(window.dashboardConfig.queryEndpoint, payload);
                if (data.error) {
                    queryResult.innerHTML = `<p class="message error">${data.error}</p>`;
                    return;
                }

                const tablesHtml = renderQueryTables(data.tables);
                queryResult.innerHTML = `
                    <p><strong>Summary:</strong> ${data.summary}</p>
                    <p><strong>Rows considered:</strong> ${data.row_count}</p>
                    ${tablesHtml || "<p>No tabular output was needed for this query.</p>"}
                `;
            } catch (error) {
                queryResult.innerHTML = "<p class='message error'>Query failed. Please try again.</p>";
            }
        });
    }
});
