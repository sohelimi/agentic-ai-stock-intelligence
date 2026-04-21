const API_URL = "http://127.0.0.1:9000";

const form = document.getElementById("ticket-form");
const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");

function renderList(items) {
  return `<ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>`;
}

function renderAgentNetwork(items) {
  return `<ul>${items.map((item) => `<li><strong>${item.agent_id}</strong> -> ${item.handoff_to}: ${item.responsibility}</li>`).join("")}</ul>`;
}

function renderTools(items) {
  return `<ul>${items.map((item) => `<li><strong>${item.tool_name}</strong> on ${item.server}: ${item.purpose}</li>`).join("")}</ul>`;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const customer = document.getElementById("customer").value.trim();
  const issue = document.getElementById("issue").value.trim();
  const impact = document.getElementById("impact").value.trim();

  if (issue.length < 8) {
    statusEl.textContent = "Need more detail";
    resultEl.className = "result";
    resultEl.innerHTML = "<p>Please provide a more complete issue description.</p>";
    return;
  }

  statusEl.textContent = "Analyzing";
  resultEl.className = "result";
  resultEl.innerHTML = "<p>Running severity, routing, and response drafting...</p>";

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ customer, issue, impact }),
    });

    if (!response.ok) {
      throw new Error(`Request failed with status ${response.status}`);
    }

    const data = await response.json();
    resultEl.innerHTML = `
      <section>
        <h3>Severity</h3>
        <p>${data.severity}</p>
      </section>
      <section>
        <h3>Recommended Owner</h3>
        <p>${data.recommended_owner}</p>
      </section>
      <section>
        <h3>Response SLA</h3>
        <p>${data.response_sla}</p>
      </section>
      <section>
        <h3>Selected Playbook</h3>
        <p>${data.selected_playbook}</p>
      </section>
      <section>
        <h3>Draft Reply</h3>
        <p>${data.draft_reply}</p>
      </section>
      <section>
        <h3>Ops Checklist</h3>
        ${renderList(data.ops_checklist)}
      </section>
      <section>
        <h3>Agent Workflow</h3>
        ${renderList(data.steps.map((step) => `${step.name}: ${step.summary}`))}
      </section>
      <section>
        <h3>A2A Handoffs</h3>
        ${renderAgentNetwork(data.agent_network)}
      </section>
      <section>
        <h3>MCP Tools</h3>
        ${renderTools(data.mcp_tools)}
      </section>
    `;
    statusEl.textContent = "Complete";
  } catch (error) {
    statusEl.textContent = "Error";
    resultEl.innerHTML = `<p>${error.message}</p>`;
  }
});
