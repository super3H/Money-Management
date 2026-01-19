const apiBase = "";

const state = {
  module: "collection",
  date: new Date().toISOString().slice(0, 10),
  snapshot: null,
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
const refreshBtn = document.getElementById("refreshBtn");
const searchBtn = document.getElementById("searchBtn");
const searchInput = document.getElementById("searchInput");
const searchResults = document.getElementById("searchResults");
const providerSelect = document.getElementById("providerSelect");
const analyzeBtn = document.getElementById("analyzeBtn");

dateInput.value = state.date;

async function fetchSnapshot() {
  const res = await fetch(`${apiBase}/api/overview?date=${state.date}`);
  state.snapshot = await res.json();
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

document.querySelectorAll(".menu-item").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".menu-item").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state.module = btn.dataset.module;
    render();
  });
});

refreshBtn.addEventListener("click", () => {
  state.date = dateInput.value;
  fetchSnapshot();
});

searchBtn.addEventListener("click", async () => {
  const keyword = searchInput.value.trim();
  if (!keyword) {
    searchResults.innerHTML = "<div class='card'>请输入关键词</div>";
    return;
  }
  const res = await fetch(`${apiBase}/api/knowledge/search?q=${encodeURIComponent(keyword)}`);
  const data = await res.json();
  searchResults.innerHTML = "";
  if (!data.results || data.results.length === 0) {
    searchResults.innerHTML = "<div class='card'>未找到结果</div>";
    return;
  }
  data.results.forEach((item) => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `<div class="card-title">${item.title}</div><div class="card-meta">匹配度 ${item.score}</div><div>${item.snippet}</div>`;
    searchResults.appendChild(card);
  });
});

analyzeBtn.addEventListener("click", async () => {
  const provider = providerSelect.value;
  const res = await fetch(`${apiBase}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ date: state.date, provider }),
  });
  const data = await res.json();
  if (state.snapshot) {
    state.snapshot.analysis = data.analysis;
    state.snapshot.recommendation = data.recommendation;
  }
  if (state.module === "analysis") {
    renderAnalysis(data.analysis);
  }
  if (state.module === "recommendation") {
    renderRecommendation(data.recommendation);
  }
});

async function loadProviders() {
  const res = await fetch(`${apiBase}/api/providers`);
  const data = await res.json();
  providerSelect.innerHTML = "";
  data.providers.forEach((provider) => {
    const option = document.createElement("option");
    option.value = provider;
    option.textContent = provider;
    providerSelect.appendChild(option);
  });
}

loadProviders();
fetchSnapshot();
