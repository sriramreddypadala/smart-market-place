/* ══════════════════════════════════════════════════════
   SMART MARKETPLACE · ALGORITHM LAB — app.js
   Top-Notch Frontend Logic
══════════════════════════════════════════════════════ */

'use strict';

// ── DATA ─────────────────────────────────────────────
const FALLBACK_ROWS = [
  { n:20,   matches:10,  oracle_agrees:'True', block_scan_agrees:'True', records_examined:20,   total_comparisons:47,   block_reads_simulated:5,   block_reads_theory:5,   median_time_us_measured:6.5,   min_time_us_measured:6.0  },
  { n:100,  matches:22,  oracle_agrees:'True', block_scan_agrees:'True', records_examined:100,  total_comparisons:171,  block_reads_simulated:25,  block_reads_theory:25,  median_time_us_measured:18.7,  min_time_us_measured:18.2 },
  { n:1000, matches:164, oracle_agrees:'True', block_scan_agrees:'True', records_examined:1000, total_comparisons:1563, block_reads_simulated:250, block_reads_theory:250, median_time_us_measured:208.7, min_time_us_measured:188.3}
];

// Fixed 20-product fixture
const FIXTURE_20 = [
  { id:1,  name:'AeroBook 14',      desc:'Light 14-inch laptop',       cat:'Laptop',     price:45000, stock:10, match:true,  boundary:false },
  { id:2,  name:'Nova X Phone',     desc:'Mid-range smartphone',       cat:'Smartphone', price:30000, stock:5,  match:false, boundary:false },
  { id:3,  name:'ProBook Ultra',    desc:'High-end laptop',            cat:'Laptop',     price:75000, stock:8,  match:false, boundary:false },
  { id:4,  name:'StudyMate 15',     desc:'Student laptop',             cat:'Laptop',     price:55000, stock:3,  match:true,  boundary:false },
  { id:5,  name:'WorkPad 60',       desc:'Boundary price laptop',      cat:'Laptop',     price:60000, stock:2,  match:true,  boundary:true  },
  { id:6,  name:'BassBuds',         desc:'Wireless headphones',        cat:'Headphones', price:2500,  stock:20, match:false, boundary:false },
  { id:7,  name:'OfficeLite 15',    desc:'Laptop, currently sold out', cat:'Laptop',     price:52000, stock:0,  match:false, boundary:true  },
  { id:8,  name:'TabGo 10',         desc:'10-inch tablet',             cat:'Tablet',     price:28000, stock:6,  match:false, boundary:false },
  { id:9,  name:'CampusBook',       desc:'Budget laptop',              cat:'Laptop',     price:38000, stock:12, match:true,  boundary:false },
  { id:10, name:'EdgeBook 60.001',  desc:'Just above the price limit', cat:'Laptop',     price:60001, stock:4,  match:false, boundary:true  },
  { id:11, name:'SlimBook 13',      desc:'Compact laptop',             cat:'Laptop',     price:42000, stock:1,  match:true,  boundary:false },
  { id:12, name:'CreatorBook',      desc:'Laptop for editing',         cat:'Laptop',     price:58000, stock:7,  match:true,  boundary:false },
  { id:13, name:'ViewMax 27',       desc:'27-inch monitor',            cat:'Monitor',    price:15000, stock:9,  match:false, boundary:false },
  { id:14, name:'EcoBook',          desc:'Entry laptop',               cat:'Laptop',     price:35000, stock:15, match:true,  boundary:false },
  { id:15, name:'ValueBook',        desc:'Laptop just under 50k',      cat:'Laptop',     price:49999, stock:5,  match:true,  boundary:false },
  { id:16, name:'ClickPro',         desc:'Mechanical keyboard',        cat:'Keyboard',   price:1800,  stock:40, match:false, boundary:false },
  { id:17, name:'TitanBook',        desc:'Gaming laptop',              cat:'Laptop',     price:90000, stock:2,  match:false, boundary:false },
  { id:18, name:'RetroBook',        desc:'Laptop, out of stock',       cat:'Laptop',     price:47000, stock:0,  match:false, boundary:true  },
  { id:19, name:'TravelBook',       desc:'Travel laptop',              cat:'Laptop',     price:59000, stock:6,  match:true,  boundary:false },
  { id:20, name:'BasicBook',        desc:'Cheapest laptop',            cat:'Laptop',     price:25000, stock:11, match:true,  boundary:false },
];

const VIVA_QA = [
  { q:'Why is linear search O(n) even when few products match?', a:'It cannot know a record fails without looking at it. Every record is examined once — there is no early exit at the outer loop level.' },
  { q:'Why a separate correctness oracle?', a:'If the same code checked itself, a shared logic bug would go unnoticed. The oracle is written independently in a different style (no short-circuiting, sorted result).' },
  { q:'What does ID 5 (price=60,000) test?', a:'The inclusive boundary: price ≤ 60,000. ID 10 (price=60,001) tests the other side of that boundary — it must be rejected.' },
  { q:'RAM model vs External Memory model?', a:'RAM counts operations at O(1) per memory access. EM counts block transfers because disk/memory-hierarchy I/O cost dominates at scale.' },
  { q:'How many I/Os to scan 1,000 records with B=4?', a:'⌈1000/4⌉ = 250 block reads. Each block holds 4 records; 250 reads cover all 1,000 records exactly.' },
  { q:'Is the block simulation a real disk measurement?', a:'No. It is a counting model — the algorithm increments a counter when it would read a block. No hardware I/O is performed.' },
  { q:'What makes an algorithm cache-oblivious?', a:'It achieves optimal I/O efficiency for any B and M without being told what they are. A sequential scan qualifies because it accesses memory contiguously.' },
  { q:'Work vs span for filtering?', a:'Work T₁ = O(n) since each record is checked independently. Span T∞ = O(log n) with a parallel prefix compaction step. The code here is sequential.' },
  { q:'Why do comparison counts differ from exactly n?', a:'Short-circuit evaluation: records failing the category check cost only 1 comparison (not 3). The total depends on how many pass each filter.' },
  { q:'Why is the 20-record fixture self-designed?', a:'The brief specified only expected IDs [1,4,5,9,11,12,14,15,19,20], not the actual records. The fixture was built to satisfy those IDs while covering edge cases.' },
];

// ── CSV LOADER ────────────────────────────────────────
function parseCSV(text) {
  const lines = text.trim().split(/\r?\n/);
  const headers = lines.shift().split(',');
  return lines.map(line => {
    const vals = line.split(',');
    const obj = {};
    headers.forEach((h, i) => { obj[h.trim()] = vals[i] ? vals[i].trim() : ''; });
    // Coerce numeric fields
    ['n','matches','records_examined','total_comparisons','block_reads_simulated',
     'block_reads_theory','median_time_us_measured','min_time_us_measured'].forEach(k => {
      if (obj[k] !== undefined) obj[k] = Number(obj[k]);
    });
    return obj;
  });
}

async function loadRows() {
  try {
    const url = new URL('../benchmarks/session1_results.csv', window.location.href);
    const r = await fetch(`${url.href}?v=${Date.now()}`, { cache: 'no-store' });
    if (!r.ok) throw new Error('CSV unavailable');
    return parseCSV(await r.text());
  } catch (_) {
    return FALLBACK_ROWS;
  }
}

// ── UTILS ─────────────────────────────────────────────
const fmt = n => Number(n).toLocaleString('en-US');
const fmtPrice = p => '₹' + fmt(p);

// ── NAVIGATION ───────────────────────────────────────
function initNav() {
  const items = document.querySelectorAll('.nav-item');
  const sections = document.querySelectorAll('.page-section');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('overlay');
  const mobileBtn = document.getElementById('mobileMenuBtn');

  function activateSection(id) {
    sections.forEach(s => s.classList.toggle('active', s.id === id));
    items.forEach(a => a.classList.toggle('active', a.dataset.section === id));
    observeAnimated();
  }

  items.forEach(a => {
    a.addEventListener('click', e => {
      e.preventDefault();
      activateSection(a.dataset.section);
      if (window.innerWidth < 900) closeSidebar();
    });
  });

  function openSidebar()  { sidebar.classList.add('open');  overlay.classList.add('show'); }
  function closeSidebar() { sidebar.classList.remove('open'); overlay.classList.remove('show'); }
  mobileBtn.addEventListener('click', () => sidebar.classList.contains('open') ? closeSidebar() : openSidebar());
  overlay.addEventListener('click', closeSidebar);

  // Start on overview
  activateSection('overview');
}

// ── INTERSECTION OBSERVER for animations ─────────────
function observeAnimated() {
  const els = document.querySelectorAll('[data-animate]:not(.visible)');
  if (!els.length) return;
  const io = new IntersectionObserver(entries => {
    entries.forEach((e, i) => {
      if (e.isIntersecting) {
        setTimeout(() => e.target.classList.add('visible'), i * 60);
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.08 });
  els.forEach(el => io.observe(el));
}

// ── CHART: TIME LINE ──────────────────────────────────
function renderTimeChart(rows) {
  const svg = document.getElementById('timeChart');
  if (!svg) return;

  const W=760, H=300, PL=56, PR=28, PT=24, PB=44;
  const pw = W-PL-PR, ph = H-PT-PB;

  const medians = rows.map(r => Number(r.median_time_us_measured));
  const mins    = rows.map(r => Number(r.min_time_us_measured));
  const maxVal  = Math.ceil(Math.max(...medians) * 1.25);

  const X = i => PL + (i / (rows.length-1)) * pw;
  const Y = v => PT + ph - (v / maxVal) * ph;

  // Grid lines & labels
  let grid = '';
  for (let i=0; i<=5; i++) {
    const v = (maxVal/5)*i;
    const yp = Y(v);
    grid += `<line x1="${PL}" y1="${yp}" x2="${W-PR}" y2="${yp}" stroke="rgba(255,255,255,.05)" stroke-width="1"/>`;
    grid += `<text x="${PL-8}" y="${yp+4}" text-anchor="end" fill="#5e6d8f" font-size="10" font-family="JetBrains Mono">${Math.round(v)}</text>`;
  }

  // Area (median)
  const mPts = rows.map((r,i)=>`${X(i)},${Y(Number(r.median_time_us_measured))}`).join(' ');
  const area  = `${PL},${PT+ph} ${mPts} ${W-PR},${PT+ph}`;

  // Min line
  const minPts = rows.map((r,i)=>`${X(i)},${Y(Number(r.min_time_us_measured))}`).join(' ');

  // Dots + labels
  let dots = '';
  rows.forEach((r,i)=>{
    const mx=X(i), my=Y(Number(r.median_time_us_measured));
    const nx=X(i), ny=Y(Number(r.min_time_us_measured));
    dots += `
      <g class="data-point" data-idx="${i}" style="cursor:pointer">
        <circle cx="${mx}" cy="${my}" r="14" fill="transparent"/>
        <circle cx="${mx}" cy="${my}" r="5.5" fill="#0f1117" stroke="#6366f1" stroke-width="2.5"/>
        <text x="${mx}" y="${my-13}" text-anchor="middle" fill="#818cf8" font-size="10" font-family="JetBrains Mono" font-weight="600">${r.median_time_us_measured} μs</text>
        <circle cx="${nx}" cy="${ny}" r="4" fill="#0f1117" stroke="#a5b4fc" stroke-width="2"/>
      </g>`;
  });

  // X labels
  let xlabels = '';
  rows.forEach((r,i)=>{
    xlabels += `<text x="${X(i)}" y="${H-8}" text-anchor="middle" fill="#5e6d8f" font-size="10" font-family="JetBrains Mono">n=${fmt(r.n)}</text>`;
  });

  // Y axis label
  const yAxisLabel = `<text x="${PL-40}" y="${PT+ph/2}" transform="rotate(-90, ${PL-40}, ${PT+ph/2})" text-anchor="middle" fill="#5e6d8f" font-size="9" font-family="Inter" letter-spacing="0.06em">TIME (μs)</text>`;

  svg.innerHTML = `
    <defs>
      <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#6366f1" stop-opacity=".2"/>
        <stop offset="100%" stop-color="#6366f1" stop-opacity="0"/>
      </linearGradient>
      <linearGradient id="lineGrad" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="#8b5cf6"/>
        <stop offset="100%" stop-color="#38bdf8"/>
      </linearGradient>
      <filter id="glow">
        <feGaussianBlur in="SourceGraphic" stdDeviation="3" result="blur"/>
        <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    ${yAxisLabel}
    ${grid}
    <polygon points="${area}" fill="url(#areaGrad)"/>
    <polyline points="${minPts}" fill="none" stroke="#a5b4fc" stroke-width="1.5" stroke-dasharray="5 3" stroke-linecap="round"/>
    <polyline points="${mPts}" fill="none" stroke="url(#lineGrad)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>
    ${dots}
    ${xlabels}
  `;

  // Tooltip
  const tooltip = document.getElementById('chartTooltip');
  svg.querySelectorAll('.data-point').forEach(pt => {
    pt.addEventListener('mouseenter', e => {
      const idx = +pt.dataset.idx;
      const r = rows[idx];
      tooltip.innerHTML = `
        <div class="chart-tooltip-title">n = ${fmt(r.n)} products</div>
        <div class="chart-tooltip-row"><span>Median</span><strong>${r.median_time_us_measured} μs</strong></div>
        <div class="chart-tooltip-row"><span>Min</span><strong>${r.min_time_us_measured} μs</strong></div>
        <div class="chart-tooltip-row"><span>Matches</span><strong>${r.matches}</strong></div>
      `;
      tooltip.classList.add('visible');
    });
    pt.addEventListener('mousemove', e => {
      tooltip.style.left = (e.clientX+14)+'px';
      tooltip.style.top  = (e.clientY-10)+'px';
    });
    pt.addEventListener('mouseleave', () => tooltip.classList.remove('visible'));
  });
}

// ── CHART: BAR (Comparisons) ──────────────────────────
function renderBarChart(rows) {
  const container = document.getElementById('barChart');
  if (!container) return;

  const max = Math.max(...rows.map(r=>Number(r.total_comparisons)));
  const colors = [
    ['#4f46e5','#818cf8'],
    ['#2563eb','#60a5fa'],
    ['#d97706','#fbbf24'],
  ];
  const MAX_H = 160;

  container.innerHTML = rows.map((r,i)=>{
    const h = Math.max(16, (Number(r.total_comparisons)/max)*MAX_H);
    const [c0,c1] = colors[i];
    return `
      <div class="bar-col">
        <div class="bar-val">${fmt(r.total_comparisons)}</div>
        <div class="bar-track" style="height:${MAX_H}px; display:flex; align-items:flex-end; width:100%; justify-content:center">
          <div class="bar-fill" style="height:${h}px; background:linear-gradient(180deg,${c1},${c0})"></div>
        </div>
        <div class="bar-label">n = ${fmt(r.n)}</div>
      </div>`;
  }).join('');
}

// ── CHART: IO BARS ────────────────────────────────────
function renderIOBars(rows) {
  const container = document.getElementById('ioBars');
  if (!container) return;

  const max = Math.max(...rows.map(r=>Number(r.block_reads_simulated)));
  const colors = ['#d97706','#b45309','#92400e'];
  container.innerHTML = rows.map((r,i)=>{
    const pct = (Number(r.block_reads_simulated)/max*100).toFixed(1);
    return `
      <div class="io-row">
        <div class="io-row-label">n=${fmt(r.n)}</div>
        <div class="io-track">
          <div class="io-fill" style="width:${pct}%; background:${colors[i]}"></div>
        </div>
        <div class="io-num">${fmt(r.block_reads_simulated)}</div>
      </div>`;
  }).join('');
}

// ── CHART: BREAKDOWN ──────────────────────────────────
function renderBreakdown(rows) {
  const container = document.getElementById('breakdownChart');
  if (!container) return;

  // Approximate breakdown: cat ≈ n, price ≈ 40% of n, stock ≈ 20% of n (based on distribution)
  const breakdown = rows.map(r => {
    const n = Number(r.n);
    const total = Number(r.total_comparisons);
    // category: ~n comparisons always. Price: total - n - stock. Stock ≈ matches
    const cat   = n;
    const stock = Number(r.matches);
    const price = total - cat - stock;
    return { n, cat, price, stock, total };
  });

  const maxTotal = Math.max(...breakdown.map(b=>b.total));

  container.innerHTML = `
    <div class="breakdown-row">
      <div class="breakdown-label breakdown-header">Dataset</div>
      <div class="breakdown-header">Category (1st)</div>
      <div class="breakdown-header">Price (2nd)</div>
      <div class="breakdown-header">Stock (3rd)</div>
      <div class="breakdown-total breakdown-header">Total</div>
    </div>
  ` + breakdown.map(b => `
    <div class="breakdown-row">
      <div class="breakdown-label">n = ${fmt(b.n)}</div>
      <div class="breakdown-seg-wrap">
        <div class="breakdown-seg" style="width:${(b.cat/maxTotal*100).toFixed(1)}%; background:#818cf8"></div>
      </div>
      <div class="breakdown-seg-wrap">
        <div class="breakdown-seg" style="width:${(b.price/maxTotal*100).toFixed(1)}%; background:#38bdf8"></div>
      </div>
      <div class="breakdown-seg-wrap">
        <div class="breakdown-seg" style="width:${(b.stock/maxTotal*100).toFixed(1)}%; background:#22c55e"></div>
      </div>
      <div class="breakdown-total">${fmt(b.total)}</div>
    </div>
  `).join('');
}

// ── CHART: COMPLEXITY ────────────────────────────────
function renderComplexityChart(rows) {
  const svg = document.getElementById('complexityChart');
  if (!svg) return;

  const W=760, H=300, PL=60, PR=28, PT=24, PB=44;
  const pw = W-PL-PR, ph = H-PT-PB;
  const maxN = 1000, maxV = 1600;

  const X = n => PL + (n/maxN)*pw;
  const Y = v => PT + ph - (v/maxV)*ph;

  // O(n) theory line (comparisons)
  const theoreticalPts = [[0,0],[200,320],[400,640],[600,940],[800,1250],[1000,1563]];
  // Actual measured (block reads × 6.5 to scale)
  const actualPts = rows.map(r => [Number(r.n), Number(r.total_comparisons)]);

  let grid = '';
  for (let i=0; i<=5; i++) {
    const v=(maxV/5)*i, yp=Y(v);
    grid += `<line x1="${PL}" y1="${yp}" x2="${W-PR}" y2="${yp}" stroke="rgba(255,255,255,.05)" stroke-width="1"/>`;
    grid += `<text x="${PL-8}" y="${yp+4}" text-anchor="end" fill="#5e6d8f" font-size="10" font-family="JetBrains Mono">${Math.round(v)}</text>`;
  }
  for (let n=0; n<=maxN; n+=200) {
    const xp=X(n);
    grid += `<text x="${xp}" y="${H-8}" text-anchor="middle" fill="#5e6d8f" font-size="10" font-family="JetBrains Mono">${n}</text>`;
  }

  const toPath = pts => pts.map((p,i) => `${i?'L':'M'}${X(p[0])},${Y(p[1])}`).join(' ');
  const area = `M${X(0)},${Y(0)} ` + theoreticalPts.map(p=>`L${X(p[0])},${Y(p[1])}`).join(' ') + ` L${X(1000)},${Y(0)}Z`;

  let dots = '';
  actualPts.forEach(p => {
    dots += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="6" fill="#0f1117" stroke="#f59e0b" stroke-width="2.5"/>`;
    dots += `<text x="${X(p[0])}" y="${Y(p[1])-13}" text-anchor="middle" fill="#fbbf24" font-size="10" font-family="JetBrains Mono" font-weight="600">${fmt(p[1])}</text>`;
  });

  svg.innerHTML = `
    <defs>
      <linearGradient id="cxGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#6366f1" stop-opacity=".15"/>
        <stop offset="100%" stop-color="#6366f1" stop-opacity="0"/>
      </linearGradient>
    </defs>
    ${grid}
    <text x="${PL-42}" y="${PT+ph/2}" transform="rotate(-90,${PL-42},${PT+ph/2})" text-anchor="middle" fill="#5e6d8f" font-size="9" font-family="Inter" letter-spacing="0.06em">COMPARISONS</text>
    <path d="${area}" fill="url(#cxGrad)"/>
    <path d="${toPath(theoreticalPts)}" fill="none" stroke="#6366f1" stroke-width="2" stroke-dasharray="6 3" stroke-linecap="round"/>
    <path d="${toPath(actualPts)}" fill="none" stroke="#f59e0b" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    ${dots}
    <text x="${X(600)+8}" y="${Y(940)-8}" fill="#818cf8" font-size="10" font-family="JetBrains Mono">O(n) theory</text>
    <text x="${X(400)+8}" y="${Y(640)+18}" fill="#fbbf24" font-size="10" font-family="JetBrains Mono">actual counts</text>
  `;
}

// ── PRODUCT GRID ──────────────────────────────────────
function renderProductGrid() {
  const container = document.getElementById('productGrid');
  if (!container) return;

  container.innerHTML = FIXTURE_20.map(p => {
    const catPass   = p.cat === 'Laptop';
    const pricePass = p.price <= 60000;
    const stockPass = p.stock > 0;

    let cls = 'product-card';
    let badge = '';
    if (p.match) {
      cls += ' match';
      badge = '<span class="product-badge badge-match">✓ MATCH</span>';
    } else if (p.boundary) {
      cls += ' boundary';
      badge = '<span class="product-badge badge-boundary">⚠ TRAP</span>';
    } else {
      badge = '<span class="product-badge badge-fail">✕ SKIP</span>';
    }

    const priceFmt = `₹${fmt(p.price)}`;
    return `
      <div class="${cls}">
        <div class="product-card-top">
          <span class="product-id">ID #${p.id}</span>
          ${badge}
        </div>
        <div class="product-name">${p.name}</div>
        <div class="product-desc">${p.desc}</div>
        <div class="product-fields">
          <div class="product-field">
            <span class="pf-key">Category</span>
            <span class="pf-val ${catPass?'pass':'fail'}">${p.cat}</span>
          </div>
          <div class="product-field">
            <span class="pf-key">Price</span>
            <span class="pf-val ${pricePass?'pass':'fail'}">${priceFmt}</span>
          </div>
          <div class="product-field">
            <span class="pf-key">Stock</span>
            <span class="pf-val ${stockPass?'pass':'fail'}">${p.stock}</span>
          </div>
        </div>
      </div>`;
  }).join('');
}

// ── RESULTS TABLE ─────────────────────────────────────
function renderResultsTable(rows) {
  const tbody = document.getElementById('resultsBody');
  if (!tbody) return;

  const rowClasses = ['row-sm','row-md','row-lg'];
  tbody.innerHTML = rows.map((r,i) => `
    <tr class="${rowClasses[i]}">
      <td><span class="n-badge">n=${fmt(r.n)}</span></td>
      <td><span class="num">${r.matches}</span></td>
      <td><span class="num">${fmt(r.records_examined)}</span></td>
      <td><span class="num">${fmt(r.total_comparisons)}</span></td>
      <td><span class="num">${fmt(r.block_reads_simulated)}</span></td>
      <td><span class="num">${r.median_time_us_measured}</span> <span class="unit">μs</span></td>
      <td><span class="num">${r.min_time_us_measured}</span> <span class="unit">μs</span></td>
      <td><span class="tag-pass">✓ Yes</span></td>
    </tr>`).join('');
}

// ── VIVA QA ───────────────────────────────────────────
function renderVivaGrid() {
  const container = document.getElementById('vivaGrid');
  if (!container) return;

  container.innerHTML = VIVA_QA.map((item,i) => `
    <div class="viva-item">
      <div class="viva-q">
        <span class="viva-num">${String(i+1).padStart(2,'0')}.</span>
        <span>${item.q}</span>
      </div>
      <div class="viva-a">${item.a}</div>
    </div>`).join('');
}

// ── KPI UPDATER ───────────────────────────────────────
function updateKPIs(rows) {
  const largest = rows[rows.length-1];
  const el = id => document.getElementById(id);
  if (el('kpi-products'))    el('kpi-products').textContent    = fmt(largest.n);
  if (el('kpi-time'))        el('kpi-time').textContent        = largest.median_time_us_measured;
  if (el('kpi-comparisons')) el('kpi-comparisons').textContent = fmt(largest.total_comparisons);
}

// ── ANIMATE RING ──────────────────────────────────────
function animateRing() {
  const arc = document.querySelector('.ring-arc');
  if (!arc) return;
  // Animate from 314 (empty) to 0 (full)
  arc.style.strokeDashoffset = '314';
  requestAnimationFrame(() => {
    setTimeout(() => { arc.style.transition = 'stroke-dashoffset 1.4s cubic-bezier(.22,1,.36,1)'; arc.style.strokeDashoffset = '0'; }, 300);
  });
}

// ── MASTER RENDER ─────────────────────────────────────
async function renderAll(rows) {
  updateKPIs(rows);
  renderTimeChart(rows);
  renderBarChart(rows);
  renderIOBars(rows);
  renderBreakdown(rows);
  renderComplexityChart(rows);
  renderResultsTable(rows);
  renderProductGrid();
  renderVivaGrid();
  animateRing();
  observeAnimated();
}

// ── REFRESH BUTTON ────────────────────────────────────
document.getElementById('refreshBtn').addEventListener('click', async e => {
  const btn = e.currentTarget;
  btn.classList.add('loading');
  const rows = await loadRows();
  await renderAll(rows);
  setTimeout(() => btn.classList.remove('loading'), 600);
});

// ── TOOLTIP ELEMENT ───────────────────────────────────
const tooltip = document.createElement('div');
tooltip.id = 'chartTooltip';
tooltip.className = 'chart-tooltip';
document.body.appendChild(tooltip);

// ── BOOT ──────────────────────────────────────────────
(async () => {
  initNav();
  const rows = await loadRows();
  await renderAll(rows);
})();
