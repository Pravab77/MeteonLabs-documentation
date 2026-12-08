// Set this to your backend address when it is ready, for example "http://localhost:8000"
const API_BASE = "http://127.0.0.1:8000";

const tabs = document.querySelectorAll(".tab");
const panels = document.querySelectorAll(".panel");
const statusEl = document.getElementById("status");
const runBtn = document.getElementById("run");
const radar = document.querySelector(".radar");

/* ---------- tabs ---------- */
function showTab(name) {
  tabs.forEach((t) => {
    const on = t.dataset.tab === name;
    t.setAttribute("aria-selected", on);
    t.tabIndex = on ? 0 : -1;
  });
  panels.forEach((p) => {
    p.hidden = p.id !== "panel-" + name;
  });
}

tabs.forEach((tab, i) => {
  tab.addEventListener("click", () => showTab(tab.dataset.tab));
  tab.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    const next =
      tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
    next.focus();
    showTab(next.dataset.tab);
  });
});

/* ---------- results ---------- */
function getValue(obj, path) {
  return path.split(".").reduce((o, k) => (o ? o[k] : undefined), obj);
}

function fillResults(data) {
  document.querySelectorAll("[data-metric]").forEach((el) => {
    const v = getValue(data, el.dataset.metric);
    if (v === undefined || v === null) {
      el.textContent = "--";
    } else if (typeof v === "string") {
      el.textContent = v;
    } else {
      el.textContent = Number(v).toLocaleString("en-IN");
    }
  });
  document.querySelectorAll("[data-risk]").forEach((el) => {
    const level = getValue(data, el.dataset.risk); // low, moderate, high, very-high, critical
    el.className = "pill" + (level ? " lv-" + level : "");
    el.textContent = level ? level.replace("-", " ") : "Not run";
  });
}

function clearResults() {
  fillResults({});
}

/* ---------- run analysis ---------- */
async function runAnalysis() {
  const district = document.getElementById("district").value;
  const event = document.getElementById("event").value;

  // speed up the radar sweep while "scanning"
  if (radar) radar.classList.add("scanning");

  if (!API_BASE) {
    clearResults();
    statusEl.textContent =
      "Backend not connected yet. Results will appear here once the API is connected.";
    setTimeout(() => radar && radar.classList.remove("scanning"), 2500);
    return;
  }

  runBtn.disabled = true;
  statusEl.textContent = "Running analysis...";
  try {
    const res = await fetch(
      `${API_BASE}/analysis?district=${district}&event=${event}`,
    );
    if (!res.ok) throw new Error("Server returned " + res.status);
    const data = await res.json();
    fillResults(data);
    statusEl.textContent = data.message || "Analysis complete.";
  } catch (err) {
    clearResults();
    statusEl.textContent = "Could not load the analysis. " + err.message;
  } finally {
    runBtn.disabled = false;
    if (radar) radar.classList.remove("scanning");
  }
}

runBtn.addEventListener("click", runAnalysis);

/* ---------- cyclone list from the backend ---------- */
async function loadEvents() {
  if (!API_BASE) return;
  const select = document.getElementById("event");
  select.disabled = true;
  statusEl.textContent = "Loading the cyclone list. The first time can take a minute.";
  try {
    const res = await fetch(`${API_BASE}/events`);
    if (!res.ok) throw new Error("Server returned " + res.status);
    const data = await res.json();
    select.innerHTML = "";
    data.events.forEach((e) => {
      const option = document.createElement("option");
      option.value = e.id;
      option.textContent = e.label;
      select.append(option);
    });
    statusEl.textContent = "Pick a district and cyclone, then run the analysis.";
  } catch (err) {
    statusEl.textContent = "Could not load the cyclone list. " + err.message;
  } finally {
    select.disabled = false;
  }
}

loadEvents();
