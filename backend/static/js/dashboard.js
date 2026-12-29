// =========================================
// 1. SAMPLE DIMENSION SCORES
// (In Phase 11 & 14, Django will send real scores from PostgreSQL)
// =========================================
const dimensionLabels = [
  "Interests",
  "Strengths",
  "Values",
  "Opportunities",
  "Directions",
];

const scoresElement = document.getElementById("ikigai-scores-data");
const dimensionScores = scoresElement
  ? JSON.parse(scoresElement.textContent)
  : [80, 80, 80, 80, 80];

const dimensionColors = [
  "#ec4899", // Interests (Rose)
  "#3b82f6", // Strengths (Blue)
  "#8b5cf6", // Values (Violet)
  "#10b981", // Opportunities (Emerald)
  "#f59e0b", // Directions (Amber)
];

// =========================================
// 2. RENDER IKIGAI RADAR CHART
// =========================================
function renderRadarChart() {
  const ctx = document.getElementById("ikigaiRadarChart");
  if (!ctx) return;

  new Chart(ctx, {
    type: "radar",
    data: {
      labels: dimensionLabels,
      datasets: [
        {
          label: "Your Ikigai Profile (%)",
          data: dimensionScores,
          backgroundColor: "rgba(55, 48, 163, 0.18)",
          borderColor: "#3730a3",
          borderWidth: 2,
          pointBackgroundColor: dimensionColors,
          pointBorderColor: "#ffffff",
          pointRadius: 5,
          pointHoverRadius: 7,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          min: 0,
          max: 100,
          ticks: {
            stepSize: 20,
            backdropColor: "transparent",
          },
          pointLabels: {
            font: {
              family: "Inter, sans-serif",
              size: 12,
              weight: "600",
            },
          },
        },
      },
      plugins: {
        legend: {
          display: false,
        },
      },
    },
  });
}

// =========================================
// 3. RENDER DIMENSION BAR CHART
// =========================================
function renderBarChart() {
  const ctx = document.getElementById("ikigaiBarChart");
  if (!ctx) return;

  new Chart(ctx, {
    type: "bar",
    data: {
      labels: dimensionLabels,
      datasets: [
        {
          label: "Score (%)",
          data: dimensionScores,
          backgroundColor: dimensionColors,
          borderRadius: 8,
          maxBarThickness: 44,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          beginAtZero: true,
          max: 100,
          ticks: {
            callback: (value) => `${value}%`,
          },
        },
      },
      plugins: {
        legend: {
          display: false,
        },
      },
    },
  });
}

// =========================================
// 4. DOWNLOAD PDF BUTTON (PREVIEW HOOK)
// =========================================
function setupPdfButton() {
  const pdfBtn = document.getElementById("download-pdf-btn");
  if (!pdfBtn) return;

  pdfBtn.addEventListener("click", () => {
    alert(
      "Server-side PDF report generation will be connected in Phase 15 (Django PDF Generator)!"
    );
  });
}

// Initialize Dashboard
document.addEventListener("DOMContentLoaded", () => {
  renderRadarChart();
  renderBarChart();
  setupPdfButton();
});