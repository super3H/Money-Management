const apiBase = "";

const state = {
  module: "collection",
  date: new Date().toISOString().slice(0, 10),
  snapshot: null,
  availableDates: [],
};

const moduleLabels = {
  collection: "数据收集",
  knowledge: "本地知识库",
  analysis: "智能分析",
  recommendation: "个性推荐",
};

const panelBody = document.getElementById("panelBody");
const panelTitle = document.getElementById("panelTitle");
const panelMeta = document.getElementById("panelMeta");
const dateInput = document.getElementById("dateInput");
const configProviderSelect = document.getElementById("configProviderSelect");
const configApiKey = document.getElementById("configApiKey");
const configBaseUrl = document.getElementById("configBaseUrl");
const saveConfigBtn = document.getElementById("saveConfigBtn");
const configStatus = document.getElementById("configStatus");

dateInput.value = state.date;

async function fetchSnapshot() {
  const res = await fetch(`${apiBase}/api/overview?date=${state.date}`);
  state.snapshot = await res.json();
  loadAvailableDates();
  updateDateHighlight();
  render();
}

function renderCards(items, fields = ["title", "content"]) {
  panelBody.innerHTML = "";
  if (!items || items.length === 0) {
    panelBody.innerHTML = "<div class='card'>暂无数据</div>";
    return;
  }
  items.forEach((item) => {
    const card = document.createElement("div");
    card.className = "card";
    const title = document.createElement("div");
    title.className = "card-title";
    title.textContent = item[fields[0]] || "未命名";
    const meta = document.createElement("div");
    meta.className = "card-meta";
    meta.textContent = item.date || item.source || "";
    const body = document.createElement("div");
    body.textContent = item[fields[1]] || "";
    card.appendChild(title);
    card.appendChild(meta);
    card.appendChild(body);
    panelBody.appendChild(card);
  });
}

function renderAnalysis(analysis) {
  panelBody.innerHTML = "";
  if (!analysis) {
    panelBody.innerHTML = "<div class='card'>暂无分析</div>";
    return;
  }
  const card = document.createElement("div");
  card.className = "card";
  const title = document.createElement("div");
  title.className = "card-title";
  title.textContent = analysis.headline;
  const meta = document.createElement("div");
  meta.className = "card-meta";
  meta.textContent = analysis.provider || "";
  const list = document.createElement("div");
  list.innerHTML = analysis.highlights.map((h) => `<div>${h}</div>`).join("");
  card.appendChild(title);
  card.appendChild(meta);
  card.appendChild(list);
  panelBody.appendChild(card);
}

function renderRecommendation(recommendation) {
  panelBody.innerHTML = "";
  if (!recommendation || recommendation.length === 0) {
    panelBody.innerHTML = "<div class='card'>暂无推荐</div>";
    return;
  }
  recommendation.forEach((item) => {
    const card = document.createElement("div");
    card.className = "card";
    card.textContent = item;
    panelBody.appendChild(card);
  });
}

function render() {
  panelTitle.textContent = moduleLabels[state.module];
  panelMeta.textContent = `数据日期：${state.date}`;
  if (!state.snapshot) {
    panelBody.innerHTML = "<div class='card'>加载中</div>";
    return;
  }
  if (state.module === "collection") {
    const items = [
      ...(state.snapshot.collection?.reports || []),
      ...(state.snapshot.collection?.news || []),
    ];
    renderCards(items);
  }
  if (state.module === "knowledge") {
    renderCards(state.snapshot.knowledge || [], ["title", "snippet"]);
  }
  if (state.module === "analysis") {
    renderAnalysis(state.snapshot.analysis);
  }
  if (state.module === "recommendation") {
    renderRecommendation(state.snapshot.recommendation);
  }
}

function updateDateHighlight() {
  if (state.availableDates.includes(state.date)) {
    dateInput.classList.add("has-content");
  } else {
    dateInput.classList.remove("has-content");
  }
}

document.querySelectorAll(".menu-item").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".menu-item").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state.module = btn.dataset.module;
    render();
  });
});

dateInput.addEventListener("change", () => {
  state.date = dateInput.value;
  fetchSnapshot();
});

async function loadAvailableDates() {
  const res = await fetch(`${apiBase}/api/available-dates`);
  const data = await res.json();
  state.availableDates = data.dates || [];
  updateDateHighlight();
}

async function loadProviders() {
  const res = await fetch(`${apiBase}/api/providers`);
  const data = await res.json();
  configProviderSelect.innerHTML = "";
  data.providers.forEach((provider) => {
    const option = document.createElement("option");
    option.value = provider;
    option.textContent = provider;
    configProviderSelect.appendChild(option);
  });
}

async function loadConfig(provider) {
  const res = await fetch(`${apiBase}/api/model-config?provider=${encodeURIComponent(provider)}`);
  const data = await res.json();
  configApiKey.value = data.apiKey || "";
  configBaseUrl.value = data.baseUrl || "";
  configStatus.textContent = data.updatedAt ? `已保存 ${data.updatedAt}` : "";
}

configProviderSelect.addEventListener("change", () => {
  loadConfig(configProviderSelect.value);
});

saveConfigBtn.addEventListener("click", async () => {
  const payload = {
    provider: configProviderSelect.value,
    apiKey: configApiKey.value.trim(),
    baseUrl: configBaseUrl.value.trim(),
  };
  const res = await fetch(`${apiBase}/api/model-config`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  configStatus.textContent = data.status === "ok" ? "保存成功" : "保存失败";
});

loadProviders().then(() => loadConfig(configProviderSelect.value));
loadAvailableDates();
fetchSnapshot();
