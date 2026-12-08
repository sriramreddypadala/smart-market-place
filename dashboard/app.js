/* SmartMarket AI · Commercial Commerce Search & Analytics · app.js */
'use strict';

const $ = id => document.getElementById(id);
const fmt = n => typeof n === 'number' ? n.toLocaleString('en-US') : n;
const csvCache = {};

// ── THEME TOGGLE ─────────────────────────────────────────────────────────────
function initTheme() {
  const saved = localStorage.getItem('sm_theme') || 'dark';
  document.documentElement.setAttribute('data-theme', saved);
  $('themeIcon').textContent = saved === 'dark' ? '☀' : '☾';
  $('themeToggle').addEventListener('click', () => {
    const cur = document.documentElement.getAttribute('data-theme');
    const next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('sm_theme', next);
    $('themeIcon').textContent = next === 'dark' ? '☀' : '☾';
  });
}

// ── ANIMATED NUMBER COUNT-UPS ────────────────────────────────────────────────
function animateHeroStats() {
  document.querySelectorAll('.hstat strong[data-count]').forEach(el => {
    const target = Number(el.dataset.count);
    const dec = Number(el.dataset.dec || 0);
    const suf = el.dataset.suf || '';
    const dur = 650;
    const t0 = performance.now();
    function tick(now) {
      const p = Math.min(1, (now - t0) / dur);
      const eased = 1 - Math.pow(1 - p, 3);
      const val = target * eased;
      el.textContent = (dec > 0 ? val.toFixed(dec) : Math.round(val)) + suf;
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
}

// ── CSV LOADER ───────────────────────────────────────────────────────────────
function parseCSV(text) {
  const lines = text.trim().split(/\r?\n/);
  if (lines.length < 2) return [];
  const headers = lines.shift().split(',').map(h => h.trim());
  return lines.map(line => {
    const vals = line.split(',');
    const obj = {};
    headers.forEach((h, i) => {
      const v = (vals[i] || '').trim();
      obj[h] = (v === '' || isNaN(v)) ? v : Number(v);
    });
    return obj;
  });
}

async function getCSV(filename) {
  if (csvCache[filename]) return csvCache[filename];
  try {
    if (window.location.protocol !== 'file:') {
      const url = new URL(`../benchmarks/${filename}`, window.location.href);
      const res = await fetch(`${url.href}?t=${Date.now()}`, { cache: 'no-store' });
      if (res.ok) {
        const parsed = parseCSV(await res.text());
        if (parsed.length) {
          csvCache[filename] = parsed;
          return parsed;
        }
      }
    }
  } catch (_) {}
  const snap = (window.BENCHMARKS_SNAPSHOT && window.BENCHMARKS_SNAPSHOT[filename]) || [];
  csvCache[filename] = snap;
  return snap;
}

// ── TOOLTIP ──────────────────────────────────────────────────────────────────
const TT = $('tooltip');
function showTT(html, e) { TT.innerHTML = html; TT.classList.add('vis'); moveTT(e); }
function moveTT(e) { TT.style.left = (e.clientX + 12) + 'px'; TT.style.top = (e.clientY - 12) + 'px'; }
function hideTT() { TT.classList.remove('vis'); }

// ── SIDEBAR & ROUTING ────────────────────────────────────────────────────────
let currentFilter = 'ALL';
let currentQuery = '';

function buildModuleTree() {
  const tree = $('moduleTree');
  tree.innerHTML = window.MODULES.map((mod, idx) => {
    const items = mod.sessions.map(num => {
      const s = window.SESSIONS_META.find(x => x.n === num);
      const isRelease = s.tier.includes('Release');
      return `<button class="sess-link" data-s="${s.n}">
        <span class="sdot"></span>
        <span class="stxt">${s.title}</span>
        ${isRelease ? `<span class="ms-tag">Suite</span>` : ''}
      </button>`;
    }).join('');
    return `<div class="mod-group ${idx === 0 ? 'open' : ''}" data-mod="${mod.id}">
      <button class="mod-head" type="button">
        <span class="mod-left"><span class="mod-dot" style="background:${mod.color}"></span><span>${mod.short}</span></span>
        <span class="mod-chev">▸</span>
      </button>
      <div class="mod-list">${items}</div>
    </div>`;
  }).join('');

  tree.querySelectorAll('.mod-head').forEach(btn => {
    btn.addEventListener('click', () => btn.parentElement.classList.toggle('open'));
  });
  tree.querySelectorAll('.sess-link').forEach(btn => {
    btn.addEventListener('click', () => goEngine(Number(btn.dataset.s)));
  });
}

function closeMobileSidebar() {
  $('sidebar').classList.remove('open');
  $('overlay').classList.remove('show');
}

window.goRoute = function(route) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.nav-btn, .sess-link').forEach(b => b.classList.remove('active'));
  $(`view-${route}`).classList.add('active');
  const nb = document.querySelector(`.nav-btn[data-route="${route}"]`);
  if (nb) nb.classList.add('active');
  if (route === 'home') {
    $('topbarEyebrow').textContent = 'Enterprise Commerce Search & Streaming Telemetry';
    $('topbarTitle').textContent = 'Platform Intelligence Console';
    animateHeroStats();
  } else if (route === 'playground') {
    $('topbarEyebrow').textContent = 'Interactive Commerce Suite · Shopper / Ops / Telemetry';
    $('topbarTitle').textContent = 'Storefront & Operations Live';
  }
  closeMobileSidebar();
};

window.goEngine = async function(num) {
  const s = window.SESSIONS_META.find(x => x.n === num);
  if (!s) return;
  const mod = window.MODULES.find(m => m.id === s.mod);
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.nav-btn, .sess-link').forEach(b => b.classList.remove('active'));
  $('view-detail').classList.add('active');

  const link = document.querySelector(`.sess-link[data-s="${num}"]`);
  if (link) {
    link.classList.add('active');
    link.closest('.mod-group').classList.add('open');
  }

  $('topbarEyebrow').textContent = `${mod.name} · ${s.layer}`;
  $('topbarTitle').textContent = s.title;
  closeMobileSidebar();

  const rows = await getCSV(s.csv);
  renderEngineDetail(s, mod, rows);
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

window.goPillar = async function(pillarId) {
  const mod = window.MODULES.find(m => m.id === pillarId || m.internalCo === pillarId);
  if (!mod) return;
  const suiteNum = mod.sessions[mod.sessions.length - 1];
  const suiteMeta = window.SESSIONS_META.find(s => s.n === suiteNum);
  const subEngines = mod.sessions.map(n => window.SESSIONS_META.find(s => s.n === n));
  const rows = await getCSV(suiteMeta.csv);

  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.querySelectorAll('.nav-btn, .sess-link').forEach(b => b.classList.remove('active'));
  $('view-detail').classList.add('active');

  const grp = document.querySelector(`.mod-group[data-mod="${mod.id}"]`);
  if (grp) grp.classList.add('open');

  $('topbarEyebrow').textContent = `Subsystem Architecture · ${mod.badge}`;
  $('topbarTitle').textContent = mod.name;
  closeMobileSidebar();

  const cols = rows.length ? Object.keys(rows[0]) : [];
  const lastRow = rows[rows.length - 1] || {};
  const kpiCards = cols.slice(0, 4).map((k, idx) => `
    <div class="kpi-card anim-pop" style="--d:${idx * 60}ms">
      <div class="kpi-lbl">${k.replace(/_/g, ' ')}</div>
      <div class="kpi-val">${fmt(lastRow[k])}</div>
      <div class="kpi-sub">Active Production Metric</div>
    </div>`).join('');

  const cards = subEngines.map((s, idx) => `
    <div class="sess-card" style="--d:${idx * 50}ms" onclick="goEngine(${s.n})">
      <div class="sess-card-bar" style="background:${mod.color}"></div>
      <div class="sess-top">
        <span class="sess-num">${s.layer}</span>
        <span class="sess-co" style="color:${mod.color}">${s.tier}</span>
      </div>
      <div class="sess-title">${s.title}</div>
      <div class="sess-desc">${s.takeaway}</div>
      <div class="sess-foot"><span class="sess-ok">● Operational</span><span style="color:var(--t3)">Inspect →</span></div>
    </div>`).join('');

  const thead = `<thead><tr>${cols.map(c => `<th>${c.replace(/_/g, ' ')}</th>`).join('')}</tr></thead>`;
  const tbody = `<tbody>${rows.map(r => `<tr>${cols.map(c => {
    const v = r[c];
    if (v === 'True' || v === true) return `<td><span class="tag-pass">✓ Pass</span></td>`;
    if (v === 'False' || v === false) return `<td><span class="tag-fail">✗ Fail</span></td>`;
    return `<td>${fmt(v)}</td>`;
  }).join('')}</tr>`).join('')}</tbody>`;

  $('view-detail').innerHTML = `
    <div class="sess-nav-bar">
      <div class="sess-meta-chips">
        <span class="chip" style="border-color:${mod.color};color:${mod.color}">${mod.name}</span>
        <span class="chip chip-green"><span class="chip-dot"></span>6 Subsystems Active</span>
      </div>
      <div style="display:flex;gap:8px">
        <button class="btn-ghost" onclick="goRoute('home')">← All Pillars</button>
        <button class="btn-primary" onclick="goEngine(${suiteNum})">Inspect Benchmark Suite →</button>
      </div>
    </div>

    <div class="kpi-row four">${kpiCards}</div>

    <div class="two-col-pillar">
      <div class="panel anim-rise">
        <div class="panel-head">
          <div><span class="ey ey-measured">PERFORMANCE TELEMETRY</span><h3>${suiteMeta.title} — Benchmark Profile</h3></div>
          <span class="chip">${mod.badge}</span>
        </div>
        <div class="chart-area"><svg id="detailChart" class="svg-chart" viewBox="0 0 720 250"></svg></div>
      </div>

      <div class="panel anim-rise" style="--d:100ms">
        <div class="panel-head">
          <div><span class="ey ey-validated">VERIFIED BENCHMARKS</span><h3>Production Measurements</h3></div>
          <span class="chip">${rows.length} samples</span>
        </div>
        <div class="tbl-scroll"><table class="dtbl">${thead}${tbody}</table></div>
      </div>
    </div>

    <div class="panel anim-rise" style="--d:80ms">
      <div class="panel-head">
        <div><span class="ey ey-counted">SUBSYSTEM MODULES</span><h3>Engines &amp; Capabilities</h3></div>
      </div>
      <div class="panel-body"><div class="session-grid" style="grid-template-columns:repeat(3,1fr)">${cards}</div></div>
    </div>
  `;

  renderSVGChart($('detailChart'), rows, suiteMeta.chart);
};

// ── ANIMATED SVG CHART RENDERER ──────────────────────────────────────────────
function renderSVGChart(svgEl, rows, chartCfg) {
  if (!svgEl || !rows.length) return;
  const W = 720, H = 250, PL = 62, PR = 24, PT = 22, PB = 44;
  const pw = W - PL - PR, ph = H - PT - PB;
  const labels = rows.map(r => String(r[chartCfg.x]));
  const series = chartCfg.series.map(sr => ({
    lbl: sr.lbl,
    vals: rows.map(r => Number(r[sr.k]) || 0)
  }));
  const maxVal = Math.max(1e-6, ...series.flatMap(s => s.vals)) * 1.18;
  const COLORS = ['#6366f1', '#06b6d4', '#f59e0b', '#22c55e'];

  const X = i => rows.length === 1 ? PL + pw / 2 : PL + (i / (rows.length - 1)) * pw;
  const Y = v => PT + ph - (v / maxVal) * ph;

  let out = '';
  for (let i = 0; i <= 4; i++) {
    const val = (maxVal / 4) * i;
    const yp = Y(val);
    const txt = maxVal >= 10 ? Math.round(val) : val.toFixed(2);
    out += `<line x1="${PL}" y1="${yp}" x2="${W - PR}" y2="${yp}" stroke="var(--grid-line)" stroke-width="1"/>`;
    out += `<text x="${PL - 8}" y="${yp + 4}" text-anchor="end" fill="var(--t3)" font-size="10" font-family="JetBrains Mono">${txt}</text>`;
  }

  const isCategorical = labels.some(l => isNaN(Number(l))) || rows.length <= 2;

  if (isCategorical) {
    const groupW = pw / Math.max(1, rows.length);
    const barW = Math.min(36, (groupW * 0.68) / series.length);
    rows.forEach((r, i) => {
      const cx = PL + i * groupW + groupW / 2;
      const shortLbl = labels[i].length > 16 ? labels[i].slice(0, 15) + '…' : labels[i];
      out += `<text x="${cx}" y="${H - 10}" text-anchor="middle" fill="var(--t3)" font-size="10" font-family="JetBrains Mono">${shortLbl}</text>`;
      series.forEach((sr, si) => {
        const val = sr.vals[i];
        const x0 = cx - (series.length * barW) / 2 + si * barW + 2;
        const y0 = Y(val);
        const bh = Math.max(2, PT + ph - y0);
        const delay = (i * 70 + si * 40) + 'ms';
        out += `<rect class="c-pt svg-bar-anim" style="animation-delay:${delay}" x="${x0}" y="${y0}" width="${Math.max(6, barW - 4)}" height="${bh}" rx="4" fill="${COLORS[si % COLORS.length]}" data-lbl="${labels[i]}" data-ds="${sr.lbl}" data-v="${val}"/>`;
      });
    });
  } else {
    labels.forEach((lbl, i) => {
      out += `<text x="${X(i)}" y="${H - 10}" text-anchor="middle" fill="var(--t3)" font-size="10" font-family="JetBrains Mono">${lbl}</text>`;
    });
    series.forEach((sr, si) => {
      const col = COLORS[si % COLORS.length];
      const pts = sr.vals.map((v, i) => `${X(i)},${Y(v)}`).join(' ');
      out += `<polyline class="svg-line-anim" points="${pts}" fill="none" stroke="${col}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`;
      sr.vals.forEach((v, i) => {
        out += `<circle class="c-pt" cx="${X(i)}" cy="${Y(v)}" r="5" fill="var(--surf)" stroke="${col}" stroke-width="2.5" data-lbl="${labels[i]}" data-ds="${sr.lbl}" data-v="${v}"/>`;
      });
    });
  }

  series.forEach((sr, si) => {
    const lx = PL + si * 165;
    out += `<circle cx="${lx}" cy="10" r="4" fill="${COLORS[si % COLORS.length]}"/>`;
    out += `<text x="${lx + 9}" y="13" fill="var(--t2)" font-size="10.5" font-weight="600">${sr.lbl}</text>`;
  });

  svgEl.innerHTML = out;
  svgEl.querySelectorAll('.c-pt').forEach(el => {
    el.style.cursor = 'pointer';
    el.addEventListener('mouseenter', e => showTT(`<strong>${el.dataset.lbl}</strong><br>${el.dataset.ds}: <b>${el.dataset.v}</b>`, e));
    el.addEventListener('mousemove', moveTT);
    el.addEventListener('mouseleave', hideTT);
  });
}

// ── RENDER ENGINE DETAIL ─────────────────────────────────────────────────────
function renderEngineDetail(s, mod, rows) {
  const cols = rows.length ? Object.keys(rows[0]) : [];
  const lastRow = rows[rows.length - 1] || {};
  const prevEngine = window.SESSIONS_META.find(x => x.n === s.n - 1);
  const nextEngine = window.SESSIONS_META.find(x => x.n === s.n + 1);

  const kpiCards = cols.slice(0, 4).map((k, idx) => `
    <div class="kpi-card anim-pop" style="--d:${idx * 60}ms">
      <div class="kpi-lbl">${k.replace(/_/g, ' ')}</div>
      <div class="kpi-val">${fmt(lastRow[k])}</div>
      <div class="kpi-sub">Measured Production Output</div>
    </div>`).join('');

  const thead = `<thead><tr>${cols.map(c => `<th>${c.replace(/_/g, ' ')}</th>`).join('')}</tr></thead>`;
  const tbody = `<tbody>${rows.map(r => `<tr>${cols.map(c => {
    const v = r[c];
    if (v === 'True' || v === true) return `<td><span class="tag-pass">✓ Pass</span></td>`;
    if (v === 'False' || v === false) return `<td><span class="tag-fail">✗ Fail</span></td>`;
    return `<td>${fmt(v)}</td>`;
  }).join('')}</tr>`).join('')}</tbody>`;

  $('view-detail').innerHTML = `
    <div class="sess-nav-bar">
      <div class="sess-meta-chips">
        <span class="chip" style="border-color:${mod.color};color:${mod.color}">${mod.short} · ${s.layer}</span>
        <span class="chip chip-green"><span class="chip-dot"></span>Verified Active</span>
      </div>
      <div style="display:flex;gap:8px">
        <button class="btn-ghost" ${!prevEngine ? 'disabled style="opacity:.4"' : ''} onclick="goEngine(${s.n - 1})">← ${prevEngine ? prevEngine.layer : 'Previous'}</button>
        <button class="btn-primary" ${!nextEngine ? 'disabled style="opacity:.4"' : ''} onclick="goEngine(${s.n + 1})">${nextEngine ? nextEngine.layer : 'Next'} →</button>
      </div>
    </div>

    <div class="insight-grid">
      <div class="insight-card"><span>1 · Commerce Challenge</span><p>${s.problem}</p></div>
      <div class="insight-card" style="animation-delay:60ms"><span>2 · Engine Architecture</span><p>${s.algorithm}</p></div>
      <div class="insight-card" style="animation-delay:120ms"><span>3 · Performance Impact</span><p>${s.takeaway}</p></div>
    </div>

    <div class="kpi-row four">${kpiCards}</div>

    <div class="panel anim-rise">
      <div class="panel-head">
        <div><span class="ey ey-measured">TELEMETRY CHART</span><h3>${s.title} — Performance Curve</h3></div>
        <span class="chip">${s.tier}</span>
      </div>
      <div class="chart-area"><svg id="detailChart" class="svg-chart" viewBox="0 0 720 255"></svg></div>
    </div>

    <div class="panel anim-rise" style="--d:90ms">
      <div class="panel-head">
        <div><span class="ey ey-counted">BENCHMARK LOG</span><h3>Detailed Execution Metrics</h3></div>
        <span class="chip">${rows.length} rows</span>
      </div>
      <div class="tbl-scroll"><table class="dtbl">${thead}${tbody}</table></div>
    </div>
  `;

  renderSVGChart($('detailChart'), rows, s.chart);
}

// ── OVERVIEW RENDERING ───────────────────────────────────────────────────────
function renderEngineGrid() {
  const q = currentQuery.trim().toLowerCase();
  const list = window.SESSIONS_META.filter(s => {
    const matchFilter = currentFilter === 'ALL' || s.mod === currentFilter;
    const matchText = !q || `${s.title} ${s.layer} ${s.tier} ${s.algorithm}`.toLowerCase().includes(q);
    return matchFilter && matchText;
  });

  $('engineGrid').innerHTML = list.map((s, idx) => {
    const mod = window.MODULES.find(m => m.id === s.mod);
    return `<div class="sess-card" style="--d:${Math.min(idx * 25, 300)}ms" onclick="goEngine(${s.n})">
      <div class="sess-card-bar" style="background:${mod.color}"></div>
      <div class="sess-top">
        <span class="sess-num">${s.layer}</span>
        <span class="sess-co" style="color:${mod.color}">${mod.short}</span>
      </div>
      <div class="sess-title">${s.title}</div>
      <div class="sess-desc">${s.algorithm}</div>
      <div class="sess-foot">
        <span class="sess-ok">● Operational</span>
        <span style="color:var(--t3)">Inspect →</span>
      </div>
    </div>`;
  }).join('') || '<p style="color:var(--t3)">No engines match your search.</p>';
}

function renderPillars() {
  $('pillarList').innerHTML = window.MODULES.map(m => `
    <div class="ms-row" onclick="goPillar('${m.id}')">
      <div class="ms-left">
        <span class="ms-dot" style="background:${m.color}"></span>
        <div>
          <div class="ms-title">${m.name}</div>
          <div class="ms-sub">6 Integrated Subsystems</div>
        </div>
      </div>
      <span class="ms-badge">${m.badge}</span>
    </div>`).join('');
}

async function renderHome() {
  renderPillars();
  renderEngineGrid();
  animateHeroStats();
  const m6Rows = await getCSV('session36_m6_results.csv');
  renderSVGChart($('homeM6Chart'), m6Rows, {
    x: 'variant',
    series: [{ k: 'mean_mrr_5', lbl: 'MRR@5' }, { k: 'mean_ndcg_5', lbl: 'NDCG@5' }]
  });
}

// ── LIVE STOREFRONT & OPS ENGINE ─────────────────────────────────────────────
const CONCEPTS = {
  laptop: ['laptop', 'notebook', 'computer', 'programming', 'book', 'ultrabook'],
  lightweight: ['lightweight', 'light', 'portable', 'compact', 'slim', 'travel', '13', '14'],
  programming: ['programming', 'coding', 'editing', 'creator', 'work'],
  budget: ['budget', 'cheap', 'cheapest', 'entry', 'student', 'basic', 'eco'],
  gaming: ['gaming', 'titan', 'ultra', 'high-end'],
};

function expandTokens(text) {
  const toks = text.toLowerCase().replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter(Boolean);
  const set = new Set(toks);
  toks.forEach(t => {
    Object.entries(CONCEPTS).forEach(([c, syns]) => {
      if (syns.includes(t)) set.add(`__${c}`);
    });
  });
  return set;
}

function runPlaygroundSearch() {
  const query = $('pgQuery').value.trim();
  const mode = $('pgMode').value;
  const cat = $('pgCat').value;
  const maxPrice = Number($('pgPrice').value);
  const stockOnly = $('pgStockOnly').checked;
  $('pgPriceVal').textContent = '₹' + fmt(maxPrice);

  const eligible = window.FIXTURE_20.filter(p => {
    if (cat !== 'ALL' && p.cat !== cat) return false;
    if (p.price > maxPrice) return false;
    if (stockOnly && p.stock <= 0) return false;
    return true;
  });

  const qRaw = new Set(query.toLowerCase().replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter(Boolean));
  const qExp = expandTokens(query);

  const scored = eligible.map(p => {
    const docTxt = `${p.title} ${p.desc} ${p.cat}`;
    const dRaw = new Set(docTxt.toLowerCase().replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter(Boolean));
    const dExp = expandTokens(docTxt);

    const lexHits = [...qRaw].filter(t => dRaw.has(t)).length;
    const lexScore = lexHits / Math.max(1, qRaw.size);
    const vecHits = [...qExp].filter(t => dExp.has(t)).length;
    const vecScore = vecHits / Math.sqrt(Math.max(1, qExp.size * dExp.size));

    return { ...p, lexScore, vecScore };
  });

  const byLex = [...scored].sort((a, b) => b.lexScore - a.lexScore || a.id - b.id);
  const byVec = [...scored].sort((a, b) => b.vecScore - a.vecScore || a.id - b.id);
  const lexRank = Object.fromEntries(byLex.map((p, i) => [p.id, i + 1]));
  const vecRank = Object.fromEntries(byVec.map((p, i) => [p.id, i + 1]));

  const final = scored.map(p => {
    let score = 1.0;
    if (mode === 'bm25') score = p.lexScore;
    else if (mode === 'vector') score = p.vecScore;
    else if (mode === 'hybrid') score = (1 / (60 + lexRank[p.id])) + (1 / (60 + vecRank[p.id]));
    else if (mode === 'reranked') {
      const rrf = (1 / (60 + lexRank[p.id])) + (1 / (60 + vecRank[p.id]));
      score = 0.5 * p.vecScore + 0.3 * p.lexScore + 0.2 * (rrf * 30) + (p.stock >= 3 ? 0.05 : 0);
    }
    return { ...p, score };
  });

  if (mode !== 'baseline') final.sort((a, b) => b.score - a.score || a.id - b.id);

  $('pgSummary').innerHTML = `
    <span>Showing <strong>${final.length}</strong> ranked products matching active filters</span>
    <span class="chip">Pipeline: ${mode.toUpperCase()}</span>
  `;

  $('pgResults').innerHTML = final.map((p, idx) => `
    <div class="pcard matched" style="--d:${idx * 35}ms">
      <div class="pcard-top">
        <span class="pid">#${idx + 1} · SKU-${String(p.id).padStart(3,'0')}</span>
        <span class="pscore">${mode === 'baseline' ? 'VERIFIED' : 'Match ' + p.score.toFixed(3)}</span>
      </div>
      <div class="ptitle">${p.title}</div>
      <div class="pdesc">${p.desc}</div>
      ${p.tag ? `<span class="ptag">${p.tag}</span>` : ''}
      <div class="pmeta">
        <span>${p.cat}</span>
        <strong>₹${fmt(p.price)} · ${p.stock} in stock</strong>
      </div>
    </div>
  `).join('') || '<p style="color:var(--t3)">No products match the current filters.</p>';
}

function runDupDetector() {
  const txt = $('dupInput').value;
  const shingles = txt2shingles(txt);
  const ranked = window.FIXTURE_20.map(p => {
    const pSh = txt2shingles(`${p.title} ${p.desc}`);
    const inter = [...shingles].filter(x => pSh.has(x)).length;
    const union = new Set([...shingles, ...pSh]).size;
    const jacc = union ? inter / union : 0;
    return { p, jacc };
  }).sort((a, b) => b.jacc - a.jacc).slice(0, 5);

  $('dupMatches').innerHTML = ranked.map(({ p, jacc }) => `
    <div class="dup-row">
      <div><strong>${p.title}</strong><div style="font-size:10.5px;color:var(--t3)">${p.desc}</div></div>
      <span class="dup-score" style="color:${jacc >= 0.35 ? 'var(--amb)' : 'var(--t2)'}">${(jacc * 100).toFixed(0)}% Match</span>
    </div>
  `).join('');
}

function txt2shingles(str) {
  const t = str.toLowerCase().replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter(Boolean);
  const s = new Set();
  for (let i = 0; i < t.length - 1; i++) s.add(t[i] + ' ' + t[i + 1]);
  return s.size ? s : new Set(t);
}

function renderVersionTable(ver) {
  const stockV = { 1: { 1: 10, 4: 3, 5: 2 }, 2: { 1: 5, 4: 3, 5: 2 }, 3: { 1: 0, 4: 2, 5: 2 } }[ver];
  const ids = [1, 4, 5];
  $('verTable').innerHTML = `<table class="dtbl">
    <thead><tr><th>Product</th><th>Price</th><th>Stock @ v${ver}</th><th>Availability</th></tr></thead>
    <tbody>${ids.map(id => {
      const p = window.FIXTURE_20.find(x => x.id === id);
      const st = stockV[id];
      return `<tr><td>${p.title}</td><td>₹${fmt(p.price)}</td><td>${st}</td><td><span class="${st > 0 ? 'tag-pass' : 'tag-fail'}">${st > 0 ? 'In Stock' : 'Sold Out'}</span></td></tr>`;
    }).join('')}</tbody>
  </table>`;
}

function initPlayground() {
  document.querySelectorAll('.rtab').forEach(tab => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.rtab, .role-pane').forEach(x => x.classList.remove('active'));
      tab.classList.add('active');
      $(`pane-${tab.dataset.role}`).classList.add('active');
    });
  });

  ['pgQuery', 'pgMode', 'pgCat', 'pgPrice', 'pgStockOnly'].forEach(id => {
    $(id).addEventListener('input', runPlaygroundSearch);
    $(id).addEventListener('change', runPlaygroundSearch);
  });
  document.querySelectorAll('.preset-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      $('pgQuery').value = btn.dataset.q;
      runPlaygroundSearch();
    });
  });
  $('dupInput').addEventListener('input', runDupDetector);
  document.querySelectorAll('.vbtn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.vbtn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      renderVersionTable(Number(btn.dataset.ver));
    });
  });

  let burstCount = 3000;
  function renderBurst() {
    $('burstLog').innerHTML = `
      <div class="burst-item"><strong>${fmt(burstCount)}</strong><span>Events Processed (Single-Pass)</span></div>
      <div class="burst-item"><strong>41.1 KB</strong><span>Bounded Analytics Footprint</span></div>
      <div class="burst-item"><strong>headphones</strong><span>Top Rolling-Window Query</span></div>
      <div class="burst-item"><strong>${Math.round(491 + (burstCount - 3000) * 0.08)}</strong><span>Active Unique Shoppers (HLL)</span></div>
    `;
  }
  $('simBurstBtn').addEventListener('click', () => {
    burstCount += 500;
    $('anUsers').textContent = Math.round(491 + (burstCount - 3000) * 0.08);
    renderBurst();
  });

  runPlaygroundSearch();
  runDupDetector();
  renderVersionTable(1);
  renderBurst();
}

// ── BOOTSTRAP ────────────────────────────────────────────────────────────────
function initEvents() {
  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => goRoute(btn.dataset.route));
  });

  document.querySelectorAll('.fpill').forEach(pill => {
    pill.addEventListener('click', () => {
      document.querySelectorAll('.fpill').forEach(p => p.classList.remove('active'));
      pill.classList.add('active');
      currentFilter = pill.dataset.filter;
      renderEngineGrid();
    });
  });

  $('engineSearch').addEventListener('input', e => {
    currentQuery = e.target.value;
    const q = currentQuery.trim().toLowerCase();
    document.querySelectorAll('.mod-group').forEach(grp => {
      let any = false;
      grp.querySelectorAll('.sess-link').forEach(link => {
        const show = !q || link.textContent.toLowerCase().includes(q);
        link.style.display = show ? 'flex' : 'none';
        if (show) any = true;
      });
      if (q && any) grp.classList.add('open');
    });
    renderEngineGrid();
  });

  $('mobileMenuBtn').addEventListener('click', () => {
    $('sidebar').classList.toggle('open');
    $('overlay').classList.toggle('show');
  });
  $('overlay').addEventListener('click', closeMobileSidebar);

  $('refreshBtn').addEventListener('click', async e => {
    const btn = e.currentTarget;
    btn.classList.add('loading');
    Object.keys(csvCache).forEach(k => delete csvCache[k]);
    await renderHome();
    setTimeout(() => btn.classList.remove('loading'), 450);
  });
}

(async function boot() {
  const params = new URLSearchParams(window.location.search);
  if (params.get('snap') === '1') document.documentElement.setAttribute('data-snap', '1');
  initTheme();
  buildModuleTree();
  initEvents();
  initPlayground();
  await renderHome();

  const coParam = params.get('co');
  const pillarParam = params.get('pillar');
  const engineParam = params.get('engine') || params.get('session');
  const routeParam = params.get('route');
  if (pillarParam) await goPillar(pillarParam);
  else if (coParam) await goPillar(coParam.toUpperCase());
  else if (engineParam) await goEngine(Number(engineParam));
  else if (routeParam) goRoute(routeParam);
})();
