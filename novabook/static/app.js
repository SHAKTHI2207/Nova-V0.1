const samples = {
  nova: `say "Hello NovaBook"\nage = 20\nif age >= 18\n    say "Adult"\n`,
  chart: `chart bar Quarterly revenue\nQ1, 120\nQ2, 180\nQ3, 160\nQ4, 240\n`,
  ml: `ml regression\n1, 2\n2, 4\n3, 5\n4, 8\n5, 10\n`,
  markdown: `# NovaBook\n\nLocal notebooks for Nova code, visualizations, and model experiments.`
};

const labels = {
  nova: ["Nova Cell", "Run Nova and inspect the compiler pipeline."],
  chart: ["Chart Cell", "Render notebook data as charts."],
  ml: ["ML Cell", "Train and visualize a local regression model."],
  markdown: ["Note Cell", "Write notebook notes."]
};

let currentKind = "nova";

const source = document.querySelector("#source");
const runButton = document.querySelector("#run-btn");
const sampleButton = document.querySelector("#sample-btn");

function setKind(kind) {
  currentKind = kind;
  document.querySelectorAll(".nav-item").forEach((button) => {
    button.classList.toggle("active", button.dataset.kind === kind);
  });
  document.querySelector("#cell-title").textContent = labels[kind][0];
  document.querySelector("#cell-subtitle").textContent = labels[kind][1];
  source.value = samples[kind];
  clearPanels();
}

function clearPanels() {
  document.querySelector("#output").textContent = "";
  document.querySelector("#tokens").textContent = "";
  document.querySelector("#ast").textContent = "";
  document.querySelector("#c").textContent = "";
  drawEmptyChart();
}

async function refreshState() {
  const response = await fetch("/api/state");
  const data = await response.json();
  const state = data.state || {};
  document.querySelector("#workspace-state").textContent = JSON.stringify({
    variables: state.variables || {},
    modules: state.modules || [],
    cells: (state.cells || []).length
  }, null, 2);
}

async function runCell() {
  runButton.disabled = true;
  runButton.textContent = "Running";

  try {
    const response = await fetch("/api/run", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({kind: currentKind, source: source.value})
    });
    const data = await response.json();
    renderResult(data.cell.output);
    await refreshState();
  } catch (error) {
    renderResult({ok: false, type: "error", message: String(error)});
  } finally {
    runButton.disabled = false;
    runButton.textContent = "Run";
  }
}

function renderResult(result) {
  const output = document.querySelector("#output");
  output.classList.toggle("error", !result.ok);
  output.textContent = result.output || result.message || result.content || "";
  document.querySelector("#tokens").textContent = result.tokens || "";
  document.querySelector("#ast").textContent = result.ast || "";
  document.querySelector("#c").textContent = result.c || "";

  if (result.type === "chart") {
    drawChart(result);
  } else if (result.type === "ml-regression") {
    drawRegression(result);
  } else {
    drawEmptyChart();
  }
}

function drawEmptyChart() {
  const canvas = document.querySelector("#chart");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#f4f7fb";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#667085";
  ctx.font = "20px system-ui";
  ctx.fillText("Run a chart or ML cell", 32, 52);
}

function drawChart(result) {
  const canvas = document.querySelector("#chart");
  const ctx = canvas.getContext("2d");
  const labels = result.labels || [];
  const values = result.values || [];
  const max = Math.max(...values, 1);
  const left = 72;
  const top = 72;
  const width = canvas.width - 112;
  const height = canvas.height - 148;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#202124";
  ctx.font = "22px system-ui";
  ctx.fillText(result.title || "Chart", 32, 40);
  ctx.strokeStyle = "#d8dee8";
  ctx.strokeRect(left, top, width, height);

  if (result.chartType === "line" || result.chartType === "scatter") {
    drawLine(ctx, values, left, top, width, height, max, result.chartType === "scatter");
  } else {
    drawBars(ctx, labels, values, left, top, width, height, max);
  }
}

function drawBars(ctx, labels, values, left, top, width, height, max) {
  const gap = 16;
  const barWidth = (width - gap * Math.max(values.length - 1, 0)) / Math.max(values.length, 1);
  values.forEach((value, index) => {
    const barHeight = (value / max) * height;
    const x = left + index * (barWidth + gap);
    const y = top + height - barHeight;
    ctx.fillStyle = "#0f766e";
    ctx.fillRect(x, y, barWidth, barHeight);
    ctx.fillStyle = "#202124";
    ctx.font = "13px system-ui";
    ctx.fillText(labels[index] || "", x, top + height + 24);
  });
}

function drawLine(ctx, values, left, top, width, height, max, scatterOnly) {
  ctx.beginPath();
  values.forEach((value, index) => {
    const x = left + (width * index) / Math.max(values.length - 1, 1);
    const y = top + height - (value / max) * height;
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  if (!scatterOnly) {
    ctx.strokeStyle = "#0f766e";
    ctx.lineWidth = 4;
    ctx.stroke();
  }
  values.forEach((value, index) => {
    const x = left + (width * index) / Math.max(values.length - 1, 1);
    const y = top + height - (value / max) * height;
    ctx.beginPath();
    ctx.arc(x, y, 6, 0, Math.PI * 2);
    ctx.fillStyle = "#0f766e";
    ctx.fill();
  });
}

function drawRegression(result) {
  const canvas = document.querySelector("#chart");
  const ctx = canvas.getContext("2d");
  const points = result.points || [];
  const xs = points.map((point) => point.x);
  const ys = points.map((point) => point.y);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const left = 72;
  const top = 72;
  const width = canvas.width - 112;
  const height = canvas.height - 148;
  const lineY = (x) => result.slope * x + result.intercept;
  const scaleX = (x) => left + ((x - minX) / Math.max(maxX - minX, 1)) * width;
  const scaleY = (y) => top + height - ((y - minY) / Math.max(maxY - minY, 1)) * height;

  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#202124";
  ctx.font = "22px system-ui";
  ctx.fillText(`${result.title}  R2 ${result.r2.toFixed(3)}`, 32, 40);
  ctx.strokeStyle = "#d8dee8";
  ctx.strokeRect(left, top, width, height);

  ctx.beginPath();
  ctx.moveTo(scaleX(minX), scaleY(lineY(minX)));
  ctx.lineTo(scaleX(maxX), scaleY(lineY(maxX)));
  ctx.strokeStyle = "#b45309";
  ctx.lineWidth = 4;
  ctx.stroke();

  points.forEach((point) => {
    ctx.beginPath();
    ctx.arc(scaleX(point.x), scaleY(point.y), 7, 0, Math.PI * 2);
    ctx.fillStyle = "#0f766e";
    ctx.fill();
  });
}

document.querySelectorAll(".nav-item").forEach((button) => {
  button.addEventListener("click", () => setKind(button.dataset.kind));
});

document.querySelectorAll(".tab").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((tab) => tab.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((panel) => panel.classList.remove("active"));
    button.classList.add("active");
    document.querySelector(`#${button.dataset.tab}`).classList.add("active");
  });
});

runButton.addEventListener("click", runCell);
sampleButton.addEventListener("click", () => setKind(currentKind));

setKind("nova");
refreshState();

