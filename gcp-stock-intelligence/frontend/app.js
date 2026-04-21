const API_BASE_URL = window.APP_CONFIG?.API_BASE_URL || "http://127.0.0.1:8090";

const form = document.getElementById("analyze-form");
const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const chartEl = document.getElementById("chart");
const trendChartEl = document.getElementById("trend-chart");
const newsWatchEl = document.getElementById("news-watch");
const insightCardsEl = document.getElementById("insight-cards");
const reportLinkEl = document.getElementById("report-link");
const metricStanceEl = document.getElementById("metric-stance");
const metricConfidenceEl = document.getElementById("metric-confidence");
const metricRiskEl = document.getElementById("metric-risk");

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function renderList(items) {
  return `<ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
}

function renderSignalCards(cards) {
  return `<ul>${cards.map((card) => `<li><strong>${escapeHtml(card.agent)}</strong> · ${escapeHtml(card.stance)} · score ${card.score}/100${renderNestedRationale(card.rationale)}</li>`).join("")}</ul>`;
}

function renderNestedRationale(items) {
  return `<div>${renderList(items)}</div>`;
}

function renderSteps(steps) {
  return `<ul>${steps.map((step) => `<li><strong>${escapeHtml(step.name)}</strong> · ${escapeHtml(step.agent)}: ${escapeHtml(step.summary)}${step.tool_calls.length ? ` <em>(tools: ${escapeHtml(step.tool_calls.join(", "))})</em>` : ""}</li>`).join("")}</ul>`;
}

function renderAgentNetwork(items) {
  return `<ul>${items.map((item) => `<li><strong>${escapeHtml(item.agent_id)}</strong>: ${escapeHtml(item.role)}. Handoffs to ${escapeHtml(item.handoff_to.join(", "))}.</li>`).join("")}</ul>`;
}

function renderTools(items) {
  return `<ul>${items.map((item) => `<li><strong>${escapeHtml(item.tool_name)}</strong> on ${escapeHtml(item.server)}: ${escapeHtml(item.description)}</li>`).join("")}</ul>`;
}

function renderGuardrails(items) {
  return `<ul>${items.map((item) => `<li><strong>${escapeHtml(item.name)}</strong>: ${escapeHtml(item.guidance)}</li>`).join("")}</ul>`;
}

function renderChart(cards) {
  return cards
    .map((card) => {
      const width = Math.max(2, Math.min(100, Number(card.score) || 0));
      return `
        <div class="chart-row">
          <div class="chart-labels">
            <span>${escapeHtml(card.agent)}</span>
            <strong>${width}/100</strong>
          </div>
          <div class="chart-bar">
            <div class="chart-bar-fill" style="width:${width}%"></div>
          </div>
        </div>
      `;
    })
    .join("");
}

function renderTrendChart(series, symbol) {
  if (!series?.length) {
    return "Trend data unavailable.";
  }

  const values = series.map((point) => Number(point.value) || 0);
  const min = Math.min(...values);
  const max = Math.max(...values);
  const range = Math.max(1, max - min);
  const width = 320;
  const height = 150;
  const padding = 16;
  const points = values
    .map((value, index) => {
      const x = padding + (index * (width - padding * 2)) / Math.max(1, values.length - 1);
      const y = height - padding - ((value - min) / range) * (height - padding * 2);
      return `${x},${y}`;
    })
    .join(" ");
  const lastValue = values[values.length - 1];
  const change = (((lastValue - values[0]) / values[0]) * 100).toFixed(1);

  return `
    <div class="trend-header">
      <div>
        <strong>${escapeHtml(symbol)} trend</strong>
        <span>${escapeHtml(series[0].label)} to ${escapeHtml(series[series.length - 1].label)}</span>
      </div>
      <strong class="trend-change ${change >= 0 ? "up" : "down"}">${change >= 0 ? "+" : ""}${change}%</strong>
    </div>
    <svg viewBox="0 0 ${width} ${height}" class="trend-svg" role="img" aria-label="${escapeHtml(symbol)} trend chart">
      <polyline points="${points}" class="trend-line" />
      ${series
        .map((point, index) => {
          const x = padding + (index * (width - padding * 2)) / Math.max(1, values.length - 1);
          const y = height - padding - ((values[index] - min) / range) * (height - padding * 2);
          return `<circle cx="${x}" cy="${y}" r="3" class="trend-dot"></circle>`;
        })
        .join("")}
    </svg>
    <div class="trend-axis">
      ${series.map((point) => `<span>${escapeHtml(point.label)}</span>`).join("")}
    </div>
  `;
}

function renderNews(items) {
  if (!items?.length) {
    return "No narrative drivers available.";
  }

  return items
    .map(
      (item) => `
        <article class="news-item">
          <div class="news-topline">
            <strong>${escapeHtml(item.headline)}</strong>
            <span class="news-tone ${escapeHtml(item.tone).toLowerCase()}">${escapeHtml(item.tone)}</span>
          </div>
          <p>${escapeHtml(item.implication)}</p>
        </article>
      `,
    )
    .join("");
}

function renderInsightCards(cards) {
  return cards
    .map(
      (card) => `
        <article class="insight-card">
          <h3>${escapeHtml(card.agent.replaceAll("-agent", "").replaceAll("-", " "))} · ${escapeHtml(card.stance)} · ${card.score}/100</h3>
          <p>${escapeHtml(card.headline)}</p>
          <p>${escapeHtml(card.detail)}</p>
        </article>
      `,
    )
    .join("");
}

function renderSummaryGrid(data) {
  return `
    <div class="summary-grid">
      <article class="summary-card">
        <span>Best setup</span>
        <strong>${escapeHtml(data.strongest_signal)}</strong>
        <p>${escapeHtml(data.suggested_action)}</p>
      </article>
      <article class="summary-card">
        <span>Main constraint</span>
        <strong>${escapeHtml(data.weakest_signal)}</strong>
        <p>${escapeHtml(data.risks[0] || "Risk conditions remain active.")}</p>
      </article>
    </div>
  `;
}

function renderDetails(data) {
  return `
    <div class="detail-panels">
      <details class="detail-panel">
        <summary>See agent reasoning</summary>
        <div class="detail-body">
          <section>
            <h3>Signal Cards</h3>
            ${renderSignalCards(data.signal_cards)}
          </section>
          <section>
            <h3>A2A Workflow</h3>
            ${renderSteps(data.steps)}
          </section>
        </div>
      </details>
      <details class="detail-panel">
        <summary>See architecture details</summary>
        <div class="detail-body">
          <section>
            <h3>Agent Network</h3>
            ${renderAgentNetwork(data.agent_network)}
          </section>
          <section>
            <h3>MCP Tools</h3>
            ${renderTools(data.mcp_tools)}
          </section>
          <section>
            <h3>Google Stack</h3>
            ${renderList(data.google_stack)}
          </section>
          <section>
            <h3>Execution Notes</h3>
            ${renderList(data.execution_notes)}
          </section>
        </div>
      </details>
    </div>
  `;
}

function updateHeadlineMetrics(data) {
  metricStanceEl.textContent = data.final_stance;
  metricConfidenceEl.textContent = `${data.confidence}/100`;
  metricRiskEl.textContent = data.guardrails?.[0]?.guidance || data.risks?.[0] || "--";
}

function buildReport(data) {
  return [
    data.title,
    "",
    `Symbol: ${data.symbol}`,
    `Final stance: ${data.final_stance}`,
    `Confidence: ${data.confidence}/100`,
    `Company: ${data.company_name}`,
    `Sector: ${data.sector}`,
    `Market style: ${data.market_style}`,
    `Best horizon: ${data.best_horizon}`,
    `Suggested action: ${data.suggested_action}`,
    `Runtime: ${data.runtime_mode}`,
    `Model: ${data.model_provider}`,
    "",
    "Executive Summary",
    data.executive_summary,
    "",
    "Ticker Thesis",
    data.ticker_thesis,
    "",
    "Recent News Watch",
    ...data.recent_news.map((item) => `- ${item.headline} [${item.tone}]: ${item.implication}`),
    "",
    "Trend Series",
    ...data.trend_series.map((point) => `- ${point.label}: ${point.value}`),
    "",
    "Signal Cards",
    ...data.signal_cards.flatMap((card) => [
      `- ${card.agent}: ${card.stance} (${card.score}/100)`,
      ...card.rationale.map((line) => `  - ${line}`),
    ]),
    "",
    "Risks",
    ...data.risks.map((item) => `- ${item}`),
    "",
    "Guardrails",
    ...data.guardrails.map((item) => `- ${item.name}: ${item.guidance}`),
  ].join("\n");
}

function updateReportLink(data) {
  const blob = new Blob([buildReport(data)], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  reportLinkEl.href = url;
  reportLinkEl.classList.remove("disabled");
  reportLinkEl.setAttribute("aria-disabled", "false");
}

function resetDashboard() {
  metricStanceEl.textContent = "Waiting";
  metricConfidenceEl.textContent = "--";
  metricRiskEl.textContent = "--";
  trendChartEl.className = "trend-chart empty";
  trendChartEl.innerHTML = "Run the agent team to render the selected ticker trend.";
  chartEl.className = "chart empty";
  chartEl.innerHTML = "Run the agent team to render specialist scores.";
  insightCardsEl.className = "insight-cards empty";
  insightCardsEl.innerHTML = "Run the agent team to render ticker-specific insights.";
  newsWatchEl.className = "news-watch empty";
  newsWatchEl.innerHTML = "Run the agent team to render the current narrative drivers.";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const symbol = document.getElementById("symbol").value.trim();
  const horizon = document.getElementById("horizon").value.trim();
  const objective = document.getElementById("objective").value.trim();
  const notes = document.getElementById("notes").value.trim();

  if (!symbol) {
    statusEl.textContent = "Need symbol";
    resultEl.className = "result";
    resultEl.innerHTML = "<p>Please enter a stock symbol.</p>";
    resetDashboard();
    return;
  }

  statusEl.textContent = "Running";
  resultEl.className = "result";
  resultEl.innerHTML = "<p>Technical, sentiment, macro, and strategy agents are evaluating the symbol...</p>";
  trendChartEl.className = "trend-chart empty";
  trendChartEl.innerHTML = "Building ticker trend...";
  chartEl.className = "chart empty";
  chartEl.innerHTML = "Building score breakdown...";
  newsWatchEl.className = "news-watch empty";
  newsWatchEl.innerHTML = "Compiling narrative drivers...";

  try {
    const response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ symbol, horizon, objective, notes }),
    });

    if (!response.ok) {
      throw new Error(`Request failed with status ${response.status}`);
    }

    const data = await response.json();
    statusEl.textContent = "Complete";
    updateHeadlineMetrics(data);
    trendChartEl.className = "trend-chart";
    trendChartEl.innerHTML = renderTrendChart(data.trend_series, data.symbol);
    chartEl.className = "chart";
    chartEl.innerHTML = renderChart(data.signal_cards);
    insightCardsEl.className = "insight-cards";
    insightCardsEl.innerHTML = renderInsightCards(data.signal_cards);
    newsWatchEl.className = "news-watch";
    newsWatchEl.innerHTML = renderNews(data.recent_news);
    updateReportLink(data);
    resultEl.innerHTML = `
      <section>
        <div class="hero-summary">
          <h3>${escapeHtml(data.company_name)} · ${escapeHtml(data.symbol)}</h3>
          <div class="ticker-meta">
            <span class="ticker-chip">${escapeHtml(data.sector)}</span>
            <span class="ticker-chip">${escapeHtml(data.market_style)}</span>
            <span class="ticker-chip">Best horizon: ${escapeHtml(data.best_horizon)}</span>
            <span class="ticker-chip">Risk: ${escapeHtml(data.risk_level)}</span>
          </div>
          <p><strong>${escapeHtml(data.title)}</strong></p>
          <p>${escapeHtml(data.ticker_thesis)}</p>
          <p>${escapeHtml(data.executive_summary)}</p>
        </div>
        <p><strong>Runtime:</strong> ${escapeHtml(data.runtime_mode)} · <strong>Model:</strong> ${escapeHtml(data.model_provider)}</p>
      </section>
      <section>
        <h3>Action Summary</h3>
        ${renderSummaryGrid(data)}
      </section>
      <section>
        <h3>Risks</h3>
        ${renderList(data.risks)}
      </section>
      <section>
        <h3>Guardrails</h3>
        ${renderGuardrails(data.guardrails)}
      </section>
      <section>
        ${renderDetails(data)}
      </section>
    `;
  } catch (error) {
    statusEl.textContent = "Error";
    resetDashboard();
    resultEl.innerHTML = `<p>${escapeHtml(error.message)}</p>`;
  }
});
