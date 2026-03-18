async function loadDashboard() {
    const [statsRes, leadsRes] = await Promise.all([
        fetch("/api/stats"),
        fetch("/api/leads")
    ]);
    const stats = await statsRes.json();
    const leads = await leadsRes.json();

    // KPI cards
    document.getElementById("kpi-total").textContent = stats.total_leads;
    document.getElementById("kpi-called").textContent = stats.called;
    document.getElementById("kpi-converted").textContent = stats.converted;
    document.getElementById("kpi-rate").textContent = stats.conversion_rate + "%";

    // Trend chart
    new Chart(document.getElementById("trend-chart"), {
        type: "line",
        data: {
            labels: stats.daily_trend.map(d => d.date.slice(5)),
            datasets: [
                {
                    label: "Leads",
                    data: stats.daily_trend.map(d => d.leads),
                    borderColor: "#3b82f6",
                    backgroundColor: "rgba(59,130,246,0.1)",
                    fill: true,
                    tension: 0.4
                },
                {
                    label: "Conversions",
                    data: stats.daily_trend.map(d => d.conversions),
                    borderColor: "#7c3aed",
                    backgroundColor: "rgba(124,58,237,0.1)",
                    fill: true,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { labels: { color: "#fff" } } },
            scales: {
                x: { ticks: { color: "#888" }, grid: { color: "rgba(255,255,255,0.05)" } },
                y: { ticks: { color: "#888" }, grid: { color: "rgba(255,255,255,0.05)" } }
            }
        }
    });

    // Funnel chart
    new Chart(document.getElementById("funnel-chart"), {
        type: "bar",
        data: {
            labels: ["Form Filled", "Called", "Converted"],
            datasets: [{
                data: [stats.funnel.form_filled, stats.funnel.called, stats.funnel.converted],
                backgroundColor: ["#3b82f6", "#7c3aed", "#10b981"]
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: "#888" }, grid: { color: "rgba(255,255,255,0.05)" } },
                y: { ticks: { color: "#888" }, grid: { color: "rgba(255,255,255,0.05)" } }
            }
        }
    });

    // Lead table (using textContent to prevent XSS)
    const tbody = document.getElementById("leads-tbody");
    tbody.innerHTML = "";
    leads.forEach(lead => {
        const tr = document.createElement("tr");
        const tdName = document.createElement("td");
        tdName.textContent = lead.name;
        const tdCompany = document.createElement("td");
        tdCompany.textContent = lead.company;
        const tdStatus = document.createElement("td");
        const badge = document.createElement("span");
        badge.className = `badge badge-${lead.status}`;
        badge.textContent = lead.status.replace("_", " ");
        tdStatus.appendChild(badge);
        const tdDuration = document.createElement("td");
        tdDuration.textContent = lead.call_duration ? lead.call_duration + "s" : "\u2014";
        const tdDate = document.createElement("td");
        tdDate.textContent = lead.created_at ? new Date(lead.created_at).toLocaleDateString() : "\u2014";
        tr.append(tdName, tdCompany, tdStatus, tdDuration, tdDate);
        tbody.appendChild(tr);
    });
}

loadDashboard();
