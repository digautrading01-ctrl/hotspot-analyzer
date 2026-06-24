/* =========================================================
   Hotspot Radar — frontend logic
   All data is loaded via fetch() from /api/*
   ========================================================= */

// ── i18n ──────────────────────────────────────────────────
const I18N = {
  en: {
    appTitle:        "Hotspot Radar",
    all:             "All",
    refresh:         "Refresh",
    search:          "Search trending topics…",
    searchResults:   "Search Results",
    clearSearch:     "Clear",
    aiAnalysis:      "AI Analysis",
    summary:         "Summary",
    categories:      "Categories",
    compare:         "Compare",
    trends:          "Trends",
    generateBtn:     "Generate with my key",
    regenerateBtn:   "Regenerate",
    generating:      "Generating analysis…",
    noAnalysis:      'No analysis yet — click <strong>Generate with my key</strong> to create one.',
    cachedAt:        "Cached",
    keyLabel:        "Key",
    keySet:          "Key ✓",
    modalTitle:      "Set Claude API Key",
    modalDesc:       "Your key is stored only in browser localStorage. It is sent per-request over HTTPS to /api/analyze and discarded immediately — never persisted by the server.",
    cancel:          "Cancel",
    save:            "Save",
    keyPlaceholder:  "sk-ant-api03-…",
    noData:          "No data yet — refresh to fetch trending data.",
    rank:            "Rank",
    heat:            "Heat",
    channel:         "Channel",
    loading:         "Loading…",
    lastUpdated:     "Updated",
    errorFetch:      "Failed to load trending data.",
    errorAnalyze:    "Analysis failed.",
    errorNoKey:      "Please set your Claude API key first (🔑 Key).",
    // Analysis section labels
    overallLabel:    "Overall",
    topTopics:       "Top topics",
    platformsLabel:  "Platforms",
    topicsLabel:     "Topics",
    crossPlatform:   "Cross-platform topics",
    uniqueTopics:    "Platform-specific",
    insights:        "Insights",
    hotNow:          "Hot right now",
    emerging:        "Emerging",
    sentiment:       "Sentiment",
  },
  zh: {
    appTitle:        "全网热点雷达",
    all:             "全部",
    refresh:         "刷新",
    search:          "搜索热点话题…",
    searchResults:   "搜索结果",
    clearSearch:     "清除",
    aiAnalysis:      "AI 分析",
    summary:         "摘要",
    categories:      "分类",
    compare:         "对比",
    trends:          "趋势",
    generateBtn:     "用我的 Key 生成",
    regenerateBtn:   "重新生成",
    generating:      "生成分析中…",
    noAnalysis:      '暂无分析 — 点击<strong>用我的 Key 生成</strong>开始。',
    cachedAt:        "缓存于",
    keyLabel:        "Key",
    keySet:          "Key ✓",
    modalTitle:      "设置 Claude API Key",
    modalDesc:       "Key 仅存储于浏览器 localStorage，每次请求通过 HTTPS 发送至 /api/analyze 后立即丢弃，服务器不会保存。",
    cancel:          "取消",
    save:            "保存",
    keyPlaceholder:  "sk-ant-api03-…",
    noData:          "暂无数据 — 点击刷新获取热榜。",
    rank:            "排名",
    heat:            "热度",
    channel:         "频道",
    loading:         "加载中…",
    lastUpdated:     "更新于",
    errorFetch:      "热榜加载失败。",
    errorAnalyze:    "分析失败。",
    errorNoKey:      "请先设置 Claude API Key（🔑 Key）。",
    overallLabel:    "总体概述",
    topTopics:       "热点话题",
    platformsLabel:  "平台",
    topicsLabel:     "话题",
    crossPlatform:   "跨平台话题",
    uniqueTopics:    "平台专属",
    insights:        "洞察",
    hotNow:          "当前最热",
    emerging:        "正在崛起",
    sentiment:       "情绪",
  },
};

// Platform display names & accent colours
const PLATFORM_META = {
  weibo:    { label: "Weibo",    zh: "微博",   color: "#e6162d" },
  zhihu:    { label: "Zhihu",    zh: "知乎",   color: "#0d6db7" },
  bilibili: { label: "Bilibili", zh: "B站",    color: "#fb7299" },
  douyin:   { label: "Douyin",   zh: "抖音",   color: "#161823" },
  toutiao:  { label: "Toutiao",  zh: "头条",   color: "#e0402f" },
  youtube:  { label: "YouTube",  zh: "YouTube",color: "#ff0000" },
};

// ── State ─────────────────────────────────────────────────
const S = {
  lang:             "en",
  theme:            "light",
  model:            "claude-sonnet-4-6",
  apiKey:           "",
  snapshots:        [],          // [{platform, fetched_at, items}]
  activePlatform:   "all",
  analysisType:     "summary",
  cachedAnalysis:   {},          // {summary: {...}, categories: {...}, …}
  searchActive:     false,
  searchQuery:      "",
};

// ── Bootstrap ─────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  loadPrefs();
  applyTheme();
  applyLang();
  fetchTrending();
});

// ── Preferences (localStorage) ────────────────────────────
function loadPrefs() {
  S.lang    = localStorage.getItem("hr_lang")    || "en";
  S.theme   = localStorage.getItem("hr_theme")   || "light";
  S.model   = localStorage.getItem("hr_model")   || "claude-sonnet-4-6";
  S.apiKey  = localStorage.getItem("hr_api_key") || "";

  document.getElementById("model-select").value = S.model;
}

function savePrefs() {
  localStorage.setItem("hr_lang",  S.lang);
  localStorage.setItem("hr_theme", S.theme);
  localStorage.setItem("hr_model", S.model);
}

// ── Theme ─────────────────────────────────────────────────
function applyTheme() {
  document.documentElement.setAttribute("data-theme", S.theme);
  document.getElementById("btn-theme").textContent = S.theme === "dark" ? "☀" : "☾";
}

function toggleTheme() {
  S.theme = S.theme === "light" ? "dark" : "light";
  applyTheme();
  savePrefs();
}

// ── Language ──────────────────────────────────────────────
function t(key) {
  return I18N[S.lang]?.[key] ?? I18N.en[key] ?? key;
}

function applyLang() {
  const zh = S.lang === "zh";
  document.documentElement.lang = S.lang;
  document.getElementById("app-title").textContent       = t("appTitle");
  document.getElementById("btn-lang").textContent        = zh ? "EN" : "中";
  document.getElementById("analysis-heading").textContent = t("aiAnalysis");
  document.getElementById("atab-summary").textContent    = t("summary");
  document.getElementById("atab-categories").textContent = t("categories");
  document.getElementById("atab-compare").textContent    = t("compare");
  document.getElementById("atab-trends").textContent     = t("trends");
  document.getElementById("tab-all").textContent         = t("all");
  document.getElementById("generate-label").textContent  = t("generateBtn");
  document.getElementById("search-input").placeholder    = t("search");
  document.getElementById("key-label").textContent       = S.apiKey ? t("keySet") : t("keyLabel");
  document.getElementById("search-results-title").textContent = t("searchResults");
  document.getElementById("btn-clear-search").textContent    = t("clearSearch");
  // Re-render platform tab labels
  document.querySelectorAll(".tab[data-platform]").forEach(btn => {
    const p = btn.dataset.platform;
    if (p === "all") return;
    const meta = PLATFORM_META[p];
    if (meta) btn.textContent = zh ? meta.zh : meta.label;
  });
  // Re-render analysis empty message
  const empty = document.getElementById("analysis-empty");
  if (empty && !empty.classList.contains("hidden")) {
    empty.innerHTML = t("noAnalysis");
  }
}

function toggleLang() {
  S.lang = S.lang === "en" ? "zh" : "en";
  applyLang();
  savePrefs();
  // Re-fetch cached analysis for new language
  fetchCachedAnalysis();
  // Re-render current analysis if present
  renderCurrentAnalysis();
}

// ── Model ─────────────────────────────────────────────────
function onModelChange(value) {
  S.model = value;
  savePrefs();
}

// ── Key Modal ─────────────────────────────────────────────
function openKeyModal() {
  document.getElementById("modal-title").textContent = t("modalTitle");
  document.getElementById("modal-desc").textContent  = t("modalDesc");
  document.getElementById("key-input").placeholder   = t("keyPlaceholder");
  document.getElementById("btn-cancel").textContent  = t("cancel");
  document.getElementById("btn-save").textContent    = t("save");
  document.getElementById("key-input").value         = S.apiKey;
  document.getElementById("key-modal").classList.remove("hidden");
  setTimeout(() => document.getElementById("key-input").focus(), 50);
}

function closeKeyModal() {
  document.getElementById("key-modal").classList.add("hidden");
}

function maybeCloseModal(e) {
  if (e.target.id === "key-modal") closeKeyModal();
}

function saveKey() {
  const val = document.getElementById("key-input").value.trim();
  S.apiKey = val;
  localStorage.setItem("hr_api_key", val);
  document.getElementById("key-label").textContent = val ? t("keySet") : t("keyLabel");
  closeKeyModal();
}

// ── Search ────────────────────────────────────────────────
function toggleSearch() {
  S.searchActive = !S.searchActive;
  const bar = document.getElementById("search-bar");
  bar.classList.toggle("hidden", !S.searchActive);
  if (S.searchActive) document.getElementById("search-input").focus();
  else clearSearch();
}

function clearSearch() {
  S.searchQuery = "";
  document.getElementById("search-input").value = "";
  document.getElementById("search-results-section").classList.add("hidden");
  document.getElementById("trending-section").classList.remove("hidden");
}

function onSearch(q) {
  S.searchQuery = q.trim().toLowerCase();
  if (!S.searchQuery) {
    clearSearch();
    return;
  }
  const results = [];
  for (const snap of S.snapshots) {
    for (const item of snap.items) {
      if (item.title.toLowerCase().includes(S.searchQuery)) {
        results.push({ platform: snap.platform, item });
      }
    }
  }
  renderSearchResults(results);
}

function renderSearchResults(results) {
  const section = document.getElementById("search-results-section");
  const list    = document.getElementById("search-results-list");
  document.getElementById("trending-section").classList.add("hidden");
  section.classList.remove("hidden");

  if (!results.length) {
    list.innerHTML = `<p class="empty-msg">No results.</p>`;
    return;
  }
  list.innerHTML = results.map(({ platform, item }) => {
    const meta = PLATFORM_META[platform] || { label: platform, color: "#888" };
    const label = S.lang === "zh" ? (meta.zh || meta.label) : meta.label;
    return `
      <a href="${item.url || "#"}" target="_blank" rel="noopener" class="search-result-item">
        <span class="platform-badge" style="background:${meta.color}20;color:${meta.color}">${label}</span>
        <span class="result-title">${item.title}</span>
        ${item.heat ? `<span class="heat-badge">${item.heat}</span>` : ""}
      </a>`;
  }).join("");
}

// ── Data Fetching ─────────────────────────────────────────
async function fetchTrending() {
  showSkeleton();
  try {
    const resp = await fetch("/api/trending");
    if (!resp.ok) throw new Error(resp.statusText);
    S.snapshots = await resp.json();
    renderPlatformTabs();
    renderTrending();
    updateLastUpdated();
  } catch (e) {
    hideSkeleton();
    document.getElementById("trending-grid").innerHTML =
      `<p class="empty-msg col-span-full">${t("errorFetch")}</p>`;
  }
  fetchCachedAnalysis();
}

async function refreshData() {
  const btn = document.getElementById("btn-refresh");
  btn.classList.add("spinning");
  await fetchTrending();
  setTimeout(() => btn.classList.remove("spinning"), 600);
}

async function fetchCachedAnalysis() {
  try {
    const resp = await fetch(`/api/analysis/cached?language=${S.lang}`);
    if (resp.ok) {
      S.cachedAnalysis = await resp.json();
      renderCurrentAnalysis();
    }
  } catch (_) { /* silently ignore */ }
}

// ── Platform Tabs ─────────────────────────────────────────
function renderPlatformTabs() {
  const wrap = document.getElementById("platform-tabs-wrap");
  // Remove old dynamic tabs
  wrap.querySelectorAll(".tab[data-platform]:not(#tab-all)").forEach(el => el.remove());

  const platforms = [...new Set(S.snapshots.map(s => s.platform))];
  platforms.forEach(p => {
    const meta  = PLATFORM_META[p] || { label: p, zh: p, color: "#888" };
    const label = S.lang === "zh" ? meta.zh : meta.label;
    const btn   = document.createElement("button");
    btn.className      = "tab";
    btn.dataset.platform = p;
    btn.textContent    = label;
    btn.onclick        = () => selectPlatform(p);
    wrap.appendChild(btn);
  });
}

function selectPlatform(platform) {
  S.activePlatform = platform;
  document.querySelectorAll(".tab").forEach(b =>
    b.classList.toggle("active", b.dataset.platform === platform));
  renderTrending();
}

// ── Trending Render ───────────────────────────────────────
function showSkeleton() {
  document.getElementById("skeleton")?.classList.remove("hidden");
}
function hideSkeleton() {
  document.getElementById("skeleton")?.classList.add("hidden");
}

function renderTrending() {
  hideSkeleton();
  const grid = document.getElementById("trending-grid");
  let toShow = S.snapshots;
  if (S.activePlatform !== "all") {
    toShow = S.snapshots.filter(s => s.platform === S.activePlatform);
  }

  if (!toShow.length) {
    grid.innerHTML = `<p class="empty-msg col-span-full">${t("noData")}</p>`;
    return;
  }

  grid.innerHTML = toShow.map(snap => platformCard(snap)).join("");
}

function platformCard(snap) {
  const meta  = PLATFORM_META[snap.platform] || { label: snap.platform, zh: snap.platform, color: "#888" };
  const label = S.lang === "zh" ? meta.zh : meta.label;
  const items = snap.items.slice(0, 20);
  const rows  = items.map(item => itemRow(item, meta, snap.platform)).join("");
  return `
    <div class="card platform-card">
      <div class="card-head">
        <span class="platform-dot" style="background:${meta.color}"></span>
        <strong class="card-platform">${label}</strong>
      </div>
      <ol class="item-list">${rows}</ol>
    </div>`;
}

function itemRow(item, meta, platform) {
  const isYT   = platform === "youtube";
  const href   = item.url ? `href="${item.url}" target="_blank" rel="noopener"` : "";
  const heat   = item.heat   ? `<span class="heat-tag">${item.heat}</span>` : "";
  const ch     = isYT && item.channel ? `<span class="channel-tag">${item.channel}</span>` : "";
  const rank   = item.rank || "";
  return `
    <li class="item-row">
      <span class="rank-num ${rank <= 3 ? "rank-top" : ""}" style="${rank<=3?"color:"+meta.color:""}">${rank}</span>
      <a class="item-title" ${href}>${item.title}</a>
      <span class="item-meta">${heat}${ch}</span>
    </li>`;
}

function updateLastUpdated() {
  const el  = document.getElementById("last-updated");
  if (!S.snapshots.length) { el.textContent = ""; return; }
  const ts  = S.snapshots.map(s => s.fetched_at).sort().pop();
  if (!ts) return;
  const d   = new Date(ts);
  el.textContent = `${t("lastUpdated")} ${d.toLocaleTimeString()}`;
  el.classList.remove("hidden");
}

// ── AI Analysis ───────────────────────────────────────────
function selectAnalysisType(type) {
  S.analysisType = type;
  document.querySelectorAll(".atab").forEach(b =>
    b.classList.toggle("active", b.dataset.type === type));
  renderCurrentAnalysis();
}

function renderCurrentAnalysis() {
  const entry = S.cachedAnalysis[S.analysisType];
  const empty = document.getElementById("analysis-empty");
  const result= document.getElementById("analysis-result");
  const note  = document.getElementById("analysis-cache-note");
  const btn   = document.getElementById("generate-label");

  if (!entry) {
    empty.innerHTML = t("noAnalysis");
    empty.classList.remove("hidden");
    result.classList.add("hidden");
    note.classList.add("hidden");
    btn.textContent = t("generateBtn");
    return;
  }

  empty.classList.add("hidden");
  result.classList.remove("hidden");
  result.innerHTML = renderAnalysisResult(entry.result, S.analysisType);
  note.textContent = `${t("cachedAt")} ${new Date(entry.created_at).toLocaleString()}`;
  note.classList.remove("hidden");
  btn.textContent = t("regenerateBtn");
}

async function generateAnalysis() {
  if (!S.apiKey) {
    alert(t("errorNoKey"));
    openKeyModal();
    return;
  }

  // Show loading
  document.getElementById("analysis-empty").classList.add("hidden");
  document.getElementById("analysis-result").classList.add("hidden");
  document.getElementById("loading-text").textContent = t("generating");
  document.getElementById("analysis-loading").classList.remove("hidden");
  document.getElementById("btn-generate").disabled = true;

  try {
    const resp = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        apiKey:   S.apiKey,
        type:     S.analysisType,
        language: S.lang,
        model:    S.model,
        force:    true,
      }),
    });

    const data = await resp.json();
    if (!resp.ok) {
      throw new Error(data.error || t("errorAnalyze"));
    }

    S.cachedAnalysis[S.analysisType] = data;
    renderCurrentAnalysis();
  } catch (err) {
    document.getElementById("analysis-empty").innerHTML =
      `<span style="color:var(--danger)">${err.message}</span>`;
    document.getElementById("analysis-empty").classList.remove("hidden");
  } finally {
    document.getElementById("analysis-loading").classList.add("hidden");
    document.getElementById("btn-generate").disabled = false;
  }
}

// ── Analysis Renderers ────────────────────────────────────
function renderAnalysisResult(result, type) {
  switch (type) {
    case "summary":    return renderSummary(result);
    case "categories": return renderCategories(result);
    case "compare":    return renderCompare(result);
    case "trends":     return renderTrends(result);
    default:           return `<pre>${JSON.stringify(result, null, 2)}</pre>`;
  }
}

function renderSummary(r) {
  const platforms = (r.platforms || []).map(p => {
    const meta  = PLATFORM_META[p.platform] || { color: "#888" };
    const label = S.lang === "zh" ? (PLATFORM_META[p.platform]?.zh || p.display || p.platform) : (p.display || p.platform);
    const topics = (p.top_topics || []).map(tp =>
      `<span class="tag">${tp}</span>`).join("");
    return `
      <div class="result-block">
        <div class="result-block-head">
          <span class="platform-dot" style="background:${meta.color}"></span>
          <strong>${label}</strong>
        </div>
        <p class="result-text">${p.summary || ""}</p>
        ${topics ? `<div class="tags">${topics}</div>` : ""}
      </div>`;
  }).join("");

  const overall = r.overall
    ? `<div class="result-overall"><strong>${t("overallLabel")}:</strong> ${r.overall}</div>`
    : "";
  return `${overall}${platforms}`;
}

function renderCategories(r) {
  return (r.categories || []).map(cat => {
    const plats = (cat.platforms_involved || []).map(p => {
      const meta = PLATFORM_META[p] || { color: "#888" };
      return `<span class="tag" style="background:${meta.color}20;color:${meta.color}">${p}</span>`;
    }).join("");
    const topics = (cat.topics || []).map(tp =>
      `<span class="tag">${tp.title || tp}</span>`).join("");
    return `
      <div class="result-block">
        <div class="result-block-head">
          <strong>${cat.name}</strong>
          ${cat.count ? `<span class="count-badge">${cat.count}</span>` : ""}
        </div>
        <p class="result-text">${cat.description || ""}</p>
        ${plats  ? `<div class="tags">${plats}</div>`  : ""}
        ${topics ? `<div class="tags">${topics}</div>` : ""}
      </div>`;
  }).join("");
}

function renderCompare(r) {
  const cross = (r.cross_platform || []).map(item => {
    const plats = (item.platforms || []).map(p => {
      const meta = PLATFORM_META[p] || { color: "#888" };
      return `<span class="tag" style="background:${meta.color}20;color:${meta.color}">${p}</span>`;
    }).join("");
    return `
      <div class="result-block">
        <div class="result-block-head"><strong>${item.topic}</strong></div>
        <div class="tags">${plats}</div>
        ${item.significance ? `<p class="result-text">${item.significance}</p>` : ""}
      </div>`;
  }).join("");

  const unique = (r.platform_unique || []).map(item => {
    const meta = PLATFORM_META[item.platform] || { color: "#888" };
    const label = S.lang === "zh" ? (meta.zh || item.platform) : (meta.label || item.platform);
    const topics = (item.unique_topics || []).map(tp =>
      `<span class="tag">${tp}</span>`).join("");
    return `
      <div class="result-block">
        <div class="result-block-head">
          <span class="platform-dot" style="background:${meta.color}"></span>
          <strong>${label}</strong>
        </div>
        ${topics ? `<div class="tags">${topics}</div>` : ""}
        ${item.reason ? `<p class="result-text">${item.reason}</p>` : ""}
      </div>`;
  }).join("");

  const insight = r.insights
    ? `<div class="result-overall"><strong>${t("insights")}:</strong> ${r.insights}</div>`
    : "";

  return `
    ${cross  ? `<h4 class="result-section-title">${t("crossPlatform")}</h4>${cross}` : ""}
    ${unique ? `<h4 class="result-section-title">${t("uniqueTopics")}</h4>${unique}` : ""}
    ${insight}`;
}

function renderTrends(r) {
  const hot = (r.hot_right_now || []).map(item => {
    const meta = PLATFORM_META[item.platform] || { color: "#888" };
    return `
      <div class="result-block">
        <div class="result-block-head">
          <strong>${item.topic}</strong>
          ${item.platform ? `<span class="tag" style="color:${meta.color}">${item.platform}</span>` : ""}
        </div>
        ${item.why ? `<p class="result-text">${item.why}</p>` : ""}
      </div>`;
  }).join("");

  const emerging = (r.emerging || []).map(item =>
    `<div class="result-block">
      <div class="result-block-head"><strong>${item.topic}</strong></div>
      ${item.signal ? `<p class="result-text">${item.signal}</p>` : ""}
    </div>`
  ).join("");

  const sentiment = r.sentiment
    ? `<div class="result-overall"><strong>${t("sentiment")}:</strong> ${r.sentiment}</div>`
    : "";

  const insights = (r.insights || []).map(i =>
    `<li class="insight-item">• ${i}</li>`).join("");

  return `
    ${hot      ? `<h4 class="result-section-title">${t("hotNow")}</h4>${hot}` : ""}
    ${emerging ? `<h4 class="result-section-title">${t("emerging")}</h4>${emerging}` : ""}
    ${sentiment}
    ${insights ? `<ul class="insight-list">${insights}</ul>` : ""}`;
}
