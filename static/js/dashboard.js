const dashboardDataNode = document.getElementById("dashboard-data");
if (dashboardDataNode && window.Chart) {
  const stats = JSON.parse(dashboardDataNode.textContent);
  const activityCanvas = document.getElementById("activityChart");
  const leadCanvas = document.getElementById("leadChart");

  if (activityCanvas) {
    new Chart(activityCanvas, {
      type: "line",
      data: {
        labels: stats.labels,
        datasets: [{
          label: "Enquiries",
          data: stats.daily_counts,
          borderColor: "#5267e8",
          backgroundColor: "rgba(82, 103, 232, 0.12)",
          fill: true,
          tension: 0.35,
          pointRadius: 4,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
      },
    });
  }

  if (leadCanvas) {
    new Chart(leadCanvas, {
      type: "doughnut",
      data: {
        labels: ["Hot", "Warm", "Cold"],
        datasets: [{
          data: [stats.hot, stats.warm, stats.cold],
          backgroundColor: ["#ef6464", "#e9ae48", "#6a9be8"],
          borderWidth: 0,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "bottom" } },
      },
    });
  }
}
