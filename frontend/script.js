let tasks = [];

document.getElementById('addBtn').onclick = () => {
  const title = document.getElementById('title').value.trim();
  if (!title) return alert("Please enter title");

  const task = {
    id: tasks.length + 1,
    title,
    due_date: document.getElementById('due_date').value.trim() || null,
    importance: Number(document.getElementById('importance').value),
    estimated_hours: Number(document.getElementById('estimated_hours').value),
    dependencies: document.getElementById('dependencies').value
                   .split(',')
                   .map(x => x.trim())
                   .filter(Boolean)
                   .map(Number)
  };

  tasks.push(task);
  alert("Task added successfully!");
};

document.getElementById('analyzeBtn').onclick = async () => {
  let payload = tasks;

  const bulk = document.getElementById('jsonInput').value.trim();
  if (bulk) {
    try {
      payload = JSON.parse(bulk);
    } catch {
      return alert("Invalid JSON input");
    }
  }

  const strategy = document.getElementById('strategy').value;

  try {
    const res = await fetch(`http://127.0.0.1:8000/api/tasks/analyze/?strategy=${strategy}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    updateResults(data);

  } catch (err) {
    alert("Could not reach backend. Make sure server is running.");
  }
};

function updateResults(results) {
  const container = document.getElementById("results");
  container.innerHTML = "";

  results.forEach(r => {
    const div = document.createElement("div");
    div.className = "task-card";

    div.innerHTML = `
      <div class="task-title">${r.title}
        <span class="score">${r.score}</span>
      </div>
      <p>${r.explanation.urgency} — ${r.explanation.importance} — ${r.explanation.effort}</p>
      ${r.cycle ? `<p class="warn">⚠ Circular dependency detected</p>` : ""}
      <pre>${JSON.stringify(r.raw, null, 2)}</pre>
    `;

    container.appendChild(div);
  });
}
