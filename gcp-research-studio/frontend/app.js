const API_BASE_URL = "http://127.0.0.1:8080";

const form = document.getElementById("research-form");
const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");

function renderList(items) {
  return `<ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>`;
}

function renderSteps(steps) {
  return `<ul>${steps.map((step) => `<li><strong>${step.name}</strong> · ${step.agent} · ${step.summary}${step.tool_calls.length ? ` <em>(tools: ${step.tool_calls.join(", ")})</em>` : ""}</li>`).join("")}</ul>`;
}

function renderAgentNetwork(agents) {
  return `<ul>${agents.map((agent) => `<li><strong>${agent.agent_id}</strong>: ${agent.role}. ${agent.objective}</li>`).join("")}</ul>`;
}

function renderToolCatalog(tools) {
  return `<ul>${tools.map((tool) => `<li><strong>${tool.tool_name}</strong> on ${tool.server}: ${tool.description}</li>`).join("")}</ul>`;
}

function renderIntegrations(items) {
  return `<ul>${items.map((item) => `<li><strong>${item.name}</strong> (${item.kind}): ${item.purpose}</li>`).join("")}</ul>`;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const problem = document.getElementById("problem").value.trim();
  const context = document.getElementById("context").value.trim();
  const outcome = document.getElementById("outcome").value.trim();
  const industry = document.getElementById("industry").value.trim();

  if (problem.length < 10) {
    statusEl.textContent = "Need more detail";
    resultEl.className = "result";
    resultEl.innerHTML = "<p>Please provide a more specific problem statement.</p>";
    return;
  }

  statusEl.textContent = "Running";
  resultEl.className = "result";
  resultEl.innerHTML = "<p>Planning and synthesizing...</p>";

  try {
    const response = await fetch(`${API_BASE_URL}/api/research`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ problem, context, outcome, industry }),
    });

    if (!response.ok) {
      throw new Error(`Request failed with status ${response.status}`);
    }

    const data = await response.json();
    statusEl.textContent = "Complete";
    resultEl.innerHTML = `
      <section>
        <h3>${data.title}</h3>
        <p>${data.clarified_goal}</p>
      </section>
      <section>
        <h3>Plan</h3>
        ${renderList(data.plan)}
      </section>
      <section>
        <h3>Evidence</h3>
        ${renderList(data.evidence)}
      </section>
      <section>
        <h3>Solution Outline</h3>
        ${renderList(data.solution_outline)}
      </section>
      <section>
        <h3>A2A Agent Network</h3>
        ${renderAgentNetwork(data.agent_network)}
      </section>
      <section>
        <h3>MCP Tool Catalog</h3>
        ${renderToolCatalog(data.mcp_tools)}
      </section>
      <section>
        <h3>Enterprise Integrations</h3>
        ${renderIntegrations(data.integration_targets)}
      </section>
      <section>
        <h3>Next Actions</h3>
        ${renderList(data.next_actions)}
      </section>
      <section>
        <h3>Agent Workflow</h3>
        ${renderSteps(data.steps)}
      </section>
    `;
  } catch (error) {
    statusEl.textContent = "Error";
    resultEl.innerHTML = `<p>${error.message}</p>`;
  }
});
