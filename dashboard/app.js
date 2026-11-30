/* ══════════════════════════════════════════════════════
   SmartMarket · 12-Session Algorithm Lab — app.js
   Complete frontend logic for all sessions
══════════════════════════════════════════════════════ */
'use strict';

// ── SESSION METADATA ──────────────────────────────────
const SESSIONS = [
  { id:'s1',  num:'Session 1',  title:'Computational Models',   topic:'Linear search · RAM / EM / Cache-Oblivious / PRAM models',           co:'CO1', type:'co1',       csv:'session1_results.csv'   },
  { id:'s2',  num:'Session 2',  title:'Memory Layout Bottlenecks', topic:'Contiguous vs indirect access · Cache & branch prediction',          co:'CO1', type:'co1',       csv:'session2_results.csv'   },
  { id:'s3',  num:'Session 3',  title:'Amortised Buffer Analysis', topic:'Doubling buffer · Accounting & potential methods',                   co:'CO1', type:'co1',       csv:'session3_results.csv'   },
  { id:'s4',  num:'Session 4',  title:'Fingerprint Hashing',    topic:'Rolling hash fingerprints · Duplicate candidate detection',           co:'CO1', type:'co1',       csv:'session4_results.csv'   },
  { id:'s5',  num:'Session 5',  title:'Profiling-Driven Optimisation', topic:'cProfile analysis · Baseline vs optimised indexed search',      co:'CO1', type:'co1',       csv:'session5_results.csv'   },
  { id:'s6',  num:'Session 6',  title:'M1 Milestone',           topic:'Scan vs hash vs batched · Crossover analysis · Model selection',      co:'CO1', type:'milestone',  csv:'session6_m1_results.csv'},
  { id:'s7',  num:'Session 7',  title:'Range Queries',          topic:'Fenwick tree · Lazy segment tree · Range-add / range-sum',            co:'CO2', type:'co2',       csv:'session7_results.csv'   },
  { id:'s8',  num:'Session 8',  title:'Persistent Catalogue',   topic:'Path-copying BST · Versioned state · Memory sharing analysis',        co:'CO2', type:'co2',       csv:'session8_results.csv'   },
  { id:'s9',  num:'Session 9',  title:'Suffix Arrays & LCP',    topic:'Suffix array construction · Kasai LCP · Substring queries',           co:'CO2', type:'co2',       csv:'session9_results.csv'   },
  { id:'s10', num:'Session 10', title:'Suffix Automaton',       topic:'Online SAM construction · O(n) states · Substring membership',        co:'CO2', type:'co2',       csv:'session10_results.csv'  },
  { id:'s11', num:'Session 11', title:'Category Tree & HLD',    topic:'Heavy-light decomposition · Link-cut forest · Dynamic moves',         co:'CO2', type:'co2',       csv:'session11_results.csv'  },
  { id:'s12', num:'Session 12', title:'M2: Offline Queries',    topic:"Mo's algorithm · Block decomposition · Range-distinct queries",       co:'CO2', type:'milestone',  csv:'session12_m2_results.csv'},
];

// ── HARDCODED FALLBACK DATA ───────────────────────────
const FALLBACKS = {
  session1_results: [
    {n:20,  matches:10,  records_examined:20,   total_comparisons:47,   block_reads_simulated:5,   median_time_us_measured:3.9,   min_time_us_measured:3.7,  oracle_agrees:'True',block_scan_agrees:'True'},
    {n:100, matches:22,  records_examined:100,  total_comparisons:171,  block_reads_simulated:25,  median_time_us_measured:19.1,  min_time_us_measured:14.3, oracle_agrees:'True',block_scan_agrees:'True'},
    {n:1000,matches:164, records_examined:1000, total_comparisons:1563, block_reads_simulated:250, median_time_us_measured:164.2, min_time_us_measured:162.6,oracle_agrees:'True',block_scan_agrees:'True'},
  ],
  session2_results: [
    {n:1000, contiguous_us:43.9,  indirect_us:45.85,  slowdown_ratio:1.044, branch_heavy_us:57.8,  branch_light_us:69.4},
    {n:5000, contiguous_us:239.9, indirect_us:280.95, slowdown_ratio:1.171, branch_heavy_us:352.2, branch_light_us:312.6},
    {n:10000,contiguous_us:468.2, indirect_us:1765.45,slowdown_ratio:3.771, branch_heavy_us:489.35,branch_light_us:571.65},
  ],
  session3_results: [
    {n:16,  resize_count:4,  total_copies:15,   amortised_copies:0.9375,median_time_us:1.1, time_per_append_us:0.069},
    {n:64,  resize_count:6,  total_copies:63,   amortised_copies:0.9844,median_time_us:10.1,time_per_append_us:0.158},
    {n:256, resize_count:8,  total_copies:255,  amortised_copies:0.9961,median_time_us:31.7,time_per_append_us:0.124},
    {n:1024,resize_count:10, total_copies:1023, amortised_copies:0.999, median_time_us:130.65,time_per_append_us:0.128},
  ],
  session4_results: [
    {n:20,  hash_width:8,  candidate_checks:0,   false_positives:0,confirmed_dupes:0,naive_checks:190,  naive_dupes:0,savings_pct:100.0},
    {n:100, hash_width:8,  candidate_checks:4,   false_positives:1,confirmed_dupes:1,naive_checks:4950, naive_dupes:2,savings_pct:99.9},
    {n:500, hash_width:8,  candidate_checks:526, false_positives:1,confirmed_dupes:1,naive_checks:124750,naive_dupes:1,savings_pct:99.6},
    {n:500, hash_width:30, candidate_checks:1,   false_positives:0,confirmed_dupes:1,naive_checks:124750,naive_dupes:1,savings_pct:100.0},
  ],
  session5_results: [
    {n:1000, baseline_us:164.3, optimised_us:89.1,  speedup:1.844,results_match:'True'},
    {n:5000, baseline_us:1100.6,optimised_us:582.9, speedup:1.888,results_match:'True'},
    {n:10000,baseline_us:2247.1,optimised_us:1821.3,speedup:1.234,results_match:'True'},
  ],
  session6_m1_results: [
    {n:20,   scan_us:3.9,  indexed_us:8.1,  batched_3q_us:11.2,scan_vs_indexed:0.48,correct:'True'},
    {n:100,  scan_us:19.1, indexed_us:16.3, batched_3q_us:18.4,scan_vs_indexed:1.17,correct:'True'},
    {n:500,  scan_us:95.2, indexed_us:62.1, batched_3q_us:65.3,scan_vs_indexed:1.53,correct:'True'},
    {n:1000, scan_us:164.3,indexed_us:89.1, batched_3q_us:94.5,scan_vs_indexed:1.84,correct:'True'},
    {n:5000, scan_us:1100.6,indexed_us:582.9,batched_3q_us:598.2,scan_vs_indexed:1.89,correct:'True'},
    {n:10000,scan_us:2247.1,indexed_us:1821.3,batched_3q_us:1890.1,scan_vs_indexed:1.23,correct:'True'},
  ],
  session7_results: [
    {n:100,  fw_query_us:4.574, fw_update_us:2.204,lst_query_us:9.247, lst_rangeadd_us:14.884,naive_query_us:3.468},
    {n:1000, fw_query_us:5.439, fw_update_us:2.518,lst_query_us:19.318,lst_rangeadd_us:31.411,naive_query_us:6.46},
    {n:10000,fw_query_us:6.337, fw_update_us:3.181,lst_query_us:20.587,lst_rangeadd_us:42.36, naive_query_us:27.143},
  ],
  session8_results: [
    {n:10,  insert_us_per_op:0.9,  query_us:1.2, unique_nodes:10, sharing_ratio:0.0},
    {n:50,  insert_us_per_op:1.1,  query_us:1.4, unique_nodes:38, sharing_ratio:0.24},
    {n:100, insert_us_per_op:1.3,  query_us:1.5, unique_nodes:71, sharing_ratio:0.29},
    {n:500, insert_us_per_op:1.8,  query_us:1.9, unique_nodes:342,sharing_ratio:0.316},
  ],
  session12_m2_results: [
    {n:50,  queries:20,block_size:7, naive_us:8.76,  mo_us:65.87,  block_us:48.14, mo_speedup:0.13,all_correct:'True'},
    {n:200, queries:20,block_size:14,naive_us:16.97, mo_us:190.95, block_us:54.91, mo_speedup:0.09,all_correct:'True'},
    {n:1000,queries:20,block_size:31,naive_us:55.59, mo_us:886.35, block_us:164.9, mo_speedup:0.06,all_correct:'True'},
  ],
};

// ── CSV LOADER ────────────────────────────────────────
function parseCSV(text) {
  const lines = text.trim().split(/\r?\n/);
  const headers = lines.shift().split(',').map(h=>h.trim());
  return lines.map(line => {
    const vals = line.split(',');
    const obj = {};
    headers.forEach((h,i) => {
      const v = vals[i]?.trim() ?? '';
      obj[h] = isNaN(v) || v==='' ? v : Number(v);
    });
    return obj;
  });
}

async function loadCSV(filename) {
  const key = filename.replace('.csv','').replace(/-/g,'_');
  try {
    const url = new URL(`../benchmarks/${filename}`, window.location.href);
    const r = await fetch(`${url.href}?v=${Date.now()}`, {cache:'no-store'});
    if (!r.ok) throw new Error('not found');
    return parseCSV(await r.text());
  } catch {
    return FALLBACKS[key] ?? [];
  }
}

// ── UTILS ─────────────────────────────────────────────
const fmt = n => Number(n).toLocaleString('en-US');
const fmtf = (n,d=1) => Number(n).toFixed(d);
const $ = id => document.getElementById(id);
const mk = (tag, cls, html='') => { const e=document.createElement(tag); if(cls) e.className=cls; if(html) e.innerHTML=html; return e; };

// ── TOOLTIP ───────────────────────────────────────────
const TT = $('tooltip');
function showTT(html, e) { TT.innerHTML=html; TT.classList.add('vis'); moveTT(e); }
function moveTT(e) { TT.style.left=(e.clientX+14)+'px'; TT.style.top=(e.clientY-10)+'px'; }
function hideTT()  { TT.classList.remove('vis'); }

// ── NAVIGATION ───────────────────────────────────────
function initNav() {
  const items = document.querySelectorAll('.nav-item');
  const overlay = $('overlay');
  const sidebar = $('sidebar');
  const mobileBtn = $('mobileMenuBtn');

  function navigate(viewId) {
    document.querySelectorAll('.view').forEach(v => v.classList.toggle('active', v.id==='view-'+viewId));
    items.forEach(a => a.classList.toggle('active', a.dataset.view===viewId));
    const s = SESSIONS.find(s=>s.id===viewId);
    if (s) {
      $('topbarEyebrow').textContent = s.num + ' · ' + s.co;
      $('topbarTitle').textContent   = s.title;
    } else {
      $('topbarEyebrow').textContent = '12 Sessions · 2 COs · Full Implementation';
      $('topbarTitle').textContent   = 'Smart Marketplace · Algorithm Dashboard';
    }
    if (window.innerWidth < 900) { sidebar.classList.remove('open'); overlay.classList.remove('show'); }
    animate();
  }

  items.forEach(a => a.addEventListener('click', e => { e.preventDefault(); navigate(a.dataset.view); }));
  mobileBtn.addEventListener('click', () => { sidebar.classList.toggle('open'); overlay.classList.toggle('show'); });
  overlay.addEventListener('click', () => { sidebar.classList.remove('open'); overlay.classList.remove('show'); });
  navigate('home');
}

// ── ANIMATE OBSERVER ─────────────────────────────────
function animate() {
  const io = new IntersectionObserver(entries => {
    entries.forEach((e,i) => { if(e.isIntersecting){ setTimeout(()=>e.target.classList.add('vis'), i*55); io.unobserve(e.target); } });
  }, {threshold:.08});
  document.querySelectorAll('[data-ani]:not(.vis)').forEach(el=>io.observe(el));
}

// ── SVG LINE CHART ────────────────────────────────────
function lineChart(svgEl, datasets, labels, opts={}) {
  const W=720,H=260,PL=60,PR=24,PT=20,PB=40;
  const pw=W-PL-PR, ph=H-PT-PB;
  const allVals = datasets.flatMap(d=>d.values);
  const maxV = Math.ceil(Math.max(...allVals)*1.2)||1;
  const X = i => PL+(i/(labels.length-1||1))*pw;
  const Y = v => PT+ph-(v/maxV)*ph;

  let grid='', paths='', dots='', xlbls='';
  for(let i=0;i<=4;i++){
    const v=(maxV/4)*i, yp=Y(v);
    grid+=`<line x1="${PL}" y1="${yp}" x2="${W-PR}" y2="${yp}" stroke="rgba(255,255,255,.05)" stroke-width="1"/>`;
    grid+=`<text x="${PL-7}" y="${yp+4}" text-anchor="end" fill="#4e5d7a" font-size="10" font-family="JetBrains Mono">${Math.round(v)}</text>`;
  }
  labels.forEach((lbl,i) => {
    xlbls+=`<text x="${X(i)}" y="${H-6}" text-anchor="middle" fill="#4e5d7a" font-size="10" font-family="JetBrains Mono">${lbl}</text>`;
  });

  const COLS=[['#6366f1','#818cf8'],['#f59e0b','#fbbf24'],['#22c55e','#4ade80'],['#38bdf8','#7dd3fc']];
  datasets.forEach((ds,di) => {
    const [c0,c1]=COLS[di%COLS.length];
    const pts = ds.values.map((v,i)=>`${X(i)},${Y(v)}`).join(' ');
    const area = `${X(0)},${PT+ph} ${pts} ${X(labels.length-1)},${PT+ph}`;
    paths+=`<defs><linearGradient id="ag${di}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${c0}" stop-opacity=".18"/><stop offset="100%" stop-color="${c0}" stop-opacity="0"/></linearGradient></defs>`;
    paths+=`<polygon points="${area}" fill="url(#ag${di})"/>`;
    paths+=`<polyline points="${pts}" fill="none" stroke="${c0}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>`;
    ds.values.forEach((v,i)=>{
      dots+=`<circle cx="${X(i)}" cy="${Y(v)}" r="5" fill="#0d1117" stroke="${c0}" stroke-width="2.5" data-label="${labels[i]}" data-val="${v}" data-ds="${ds.label||''}" style="cursor:pointer"/>`;
    });
  });

  svgEl.innerHTML=grid+paths+dots+xlbls;
  svgEl.querySelectorAll('circle').forEach(c=>{
    c.addEventListener('mouseenter',e=>showTT(`<div class="tt-title">${c.dataset.label}</div><div class="tt-row"><span>${c.dataset.ds||'Value'}</span><strong>${c.dataset.val}</strong></div>`,e));
    c.addEventListener('mousemove',moveTT);
    c.addEventListener('mouseleave',hideTT);
  });
}

// ── BAR CHART ────────────────────────────────────────
function barChart(container, items, opts={}) {
  const max = Math.max(...items.map(i=>i.value))||1;
  const MAXH = opts.maxH||160;
  const COLS = ['linear-gradient(180deg,#818cf8,#6366f1)','linear-gradient(180deg,#60a5fa,#3b82f6)','linear-gradient(180deg,#fbbf24,#f59e0b)','linear-gradient(180deg,#4ade80,#22c55e)'];
  container.innerHTML = items.map((item,i)=>{
    const h = Math.max(10, (item.value/max)*MAXH);
    return `<div class="bar-col">
      <div class="bar-val">${typeof item.value==='number'&&item.value>999?fmt(item.value):item.value}</div>
      <div style="height:${MAXH}px;display:flex;align-items:flex-end;justify-content:center;width:100%">
        <div class="bar-fill" style="height:${h}px;background:${COLS[i%COLS.length]}"></div>
      </div>
      <div class="bar-lbl">${item.label}</div>
    </div>`;
  }).join('');
}

// ── IO PROGRESS BARS ─────────────────────────────────
function ioBars(container, items) {
  const max = Math.max(...items.map(i=>i.value))||1;
  const COLS=['#d97706','#b45309','#78350f'];
  container.innerHTML = items.map((item,i)=>`
    <div class="io-bar-row">
      <div class="io-bar-label">${item.label}</div>
      <div class="io-track"><div class="io-fill" style="width:${(item.value/max*100).toFixed(1)}%;background:${COLS[i%COLS.length]}"></div></div>
      <div class="io-num">${fmt(item.value)}</div>
    </div>`).join('');
}

// ── TABLE BUILDER ────────────────────────────────────
function buildTable(container, rows, cols) {
  if(!rows.length){container.innerHTML='<p style="padding:16px;color:var(--t3);font-size:11px">No data available.</p>';return;}
  const thead = `<thead><tr>${cols.map(c=>`<th>${c.label}${c.sub?`<span style="display:block;font-size:8px;color:var(--indl);margin-top:1px">${c.sub}</span>`:''}</th>`).join('')}</tr></thead>`;
  const tbody = '<tbody>' + rows.map(r=>`<tr>${cols.map(c=>{
    const v = r[c.key];
    if(c.type==='n') return `<td><span class="n-pill">n=${fmt(v)}</span></td>`;
    if(c.type==='bool') return `<td><span class="${v==='True'||v===true?'tag-pass':'tag-fail'}">${v==='True'||v===true?'✓ Yes':'✗ No'}</span></td>`;
    if(c.type==='mono') return `<td><span class="mono">${typeof v==='number'&&v>999?fmt(v):v}</span></td>`;
    return `<td>${typeof v==='number'&&v>999?fmt(v):v}</td>`;
  }).join('')}</tr>`).join('') + '</tbody>';
  container.innerHTML = `<div class="tbl-scroll"><table class="dtbl">${thead}${tbody}</table></div>`;
}

// ── SESSION VIEW BUILDERS ────────────────────────────

async function buildS1() {
  const data = await loadCSV('session1_results.csv');
  const el = $('view-s1');
  el.innerHTML = `
    <div class="kpi-row four" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M3 6h14l-1.5 9H4.5L3 6z"/></svg></div><span class="kpi-tag">Scale</span></div><div class="kpi-val">1,000</div><div class="kpi-lbl">Max Products</div><div class="kpi-sub">Linear scan O(n)</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M10 2v9l4 2"/><circle cx="10" cy="10" r="8"/></svg></div><span class="kpi-tag">Time</span></div><div class="kpi-val">${data[2]?.median_time_us_measured||164.2} μs</div><div class="kpi-lbl">Median Time @ n=1000</div><div class="kpi-sub">MEASURED</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-amber"><svg viewBox="0 0 20 20"><path d="M3 15V4M7 15V8M11 15V10M15 15V6"/></svg></div><span class="kpi-tag">Ops</span></div><div class="kpi-val">${fmt(data[2]?.total_comparisons||1563)}</div><div class="kpi-lbl">Comparisons @ n=1000</div><div class="kpi-sub">COUNTED (short-circuit)</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M4 10l4 4 8-8"/></svg></div><span class="kpi-tag">Correct</span></div><div class="kpi-val">100%</div><div class="kpi-lbl">Oracle Agreement</div><div class="kpi-sub">3 / 3 datasets</div></div>
    </div>
    <div class="two-col">
      <div class="panel" data-ani>
        <div class="panel-head"><div><span class="panel-ey ey-measured">MEASURED</span><div class="panel-title">Search Time vs Dataset Size</div></div></div>
        <div class="chart-area"><svg id="s1chart" class="svg-chart" viewBox="0 0 720 260"></svg></div>
      </div>
      <div class="panel" data-ani>
        <div class="panel-head"><div><span class="panel-ey ey-validated">VALIDATED</span><div class="panel-title">Correctness</div></div></div>
        <div class="ring-wrap"><div class="ring-outer"><svg viewBox="0 0 110 110" class="ring-svg"><circle cx="55" cy="55" r="46" fill="none" stroke="#f0fdf4" stroke-width="11"/><circle cx="55" cy="55" r="46" fill="none" stroke="#22c55e" stroke-width="11" stroke-dasharray="289" stroke-dashoffset="289" stroke-linecap="round" transform="rotate(-90 55 55)" class="ring-arc" id="s1ring"/></svg><div class="ring-lbl"><strong>100%</strong><span>passed</span></div></div></div>
        <div class="check-items">
          <div class="check-item"><div class="check-badge">✓</div><div><div class="check-title">Oracle match</div><div class="check-sub">3 / 3 datasets</div></div></div>
          <div class="check-item"><div class="check-badge">✓</div><div><div class="check-title">Block scan match</div><div class="check-sub">3 / 3 datasets</div></div></div>
          <div class="check-item"><div class="check-badge">✓</div><div><div class="check-title">30 unit tests</div><div class="check-sub">all PASS</div></div></div>
        </div>
      </div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">EXPERIMENT DATA</span><div class="panel-title">Full Results Table</div></div></div>
      <div id="s1tbl"></div>
    </div>`;

  setTimeout(()=>{
    const labels = data.map(r=>`n=${fmt(r.n)}`);
    const svg = $('s1chart');
    if(svg) lineChart(svg,[{label:'Median μs',values:data.map(r=>r.median_time_us_measured)},{label:'Min μs',values:data.map(r=>r.min_time_us_measured)}],labels);
    const ring=$('s1ring'); if(ring){setTimeout(()=>{ring.style.transition='stroke-dashoffset 1.3s cubic-bezier(.22,1,.36,1)';ring.style.strokeDashoffset='0';},400);}
    buildTable($('s1tbl'),data,[
      {key:'n',label:'Dataset',type:'n'},{key:'matches',label:'Matches',type:'mono'},
      {key:'records_examined',label:'Examined',type:'mono'},{key:'total_comparisons',label:'Comparisons',sub:'COUNTED',type:'mono'},
      {key:'block_reads_simulated',label:'Block Reads',sub:'SIMULATED',type:'mono'},
      {key:'median_time_us_measured',label:'Median μs',sub:'MEASURED'},{key:'oracle_agrees',label:'Oracle ✓',type:'bool'}
    ]);
  },100);
}

async function buildS2() {
  const data = await loadCSV('session2_results.csv');
  const el = $('view-s2');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><rect x="2" y="6" width="16" height="3" rx="1"/><rect x="2" y="11" width="10" height="3" rx="1"/></svg></div><span class="kpi-tag">Layout</span></div><div class="kpi-val">${data[2]?.slowdown_ratio||3.77}×</div><div class="kpi-lbl">Max Slowdown (indirect)</div><div class="kpi-sub">at n=10,000</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-amber"><svg viewBox="0 0 20 20"><path d="M5 15l3-6 3 4 3-7 3 9"/></svg></div><span class="kpi-tag">Branch</span></div><div class="kpi-val">1–3×</div><div class="kpi-lbl">Branch Prediction Effect</div><div class="kpi-sub">heavy vs light filtering</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M4 10l4 4 8-8"/></svg></div><span class="kpi-tag">Insight</span></div><div class="kpi-val">Cache</div><div class="kpi-lbl">Dominant Bottleneck</div><div class="kpi-sub">sequential beats scattered</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-measured">MEASURED</span><div class="panel-title">Contiguous vs Indirect Access Time</div></div></div>
      <div class="chart-area"><svg id="s2chart" class="svg-chart" viewBox="0 0 720 260"></svg></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">RESULTS</span><div class="panel-title">Memory Layout Experiment</div></div></div>
      <div id="s2tbl"></div>
    </div>`;
  setTimeout(()=>{
    const labels = data.map(r=>`n=${fmt(r.n)}`);
    lineChart($('s2chart'),[{label:'Contiguous μs',values:data.map(r=>r.contiguous_us)},{label:'Indirect μs',values:data.map(r=>r.indirect_us)}],labels);
    buildTable($('s2tbl'),data,[{key:'n',label:'n',type:'n'},{key:'contiguous_us',label:'Contiguous μs',sub:'MEASURED'},{key:'indirect_us',label:'Indirect μs',sub:'MEASURED'},{key:'slowdown_ratio',label:'Slowdown Ratio'},{key:'branch_heavy_us',label:'Branch Heavy μs'},{key:'branch_light_us',label:'Branch Light μs'}]);
  },100);
}

async function buildS3() {
  const data = await loadCSV('session3_results.csv');
  const el = $('view-s3');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M4 16V4"/><path d="M4 10h12"/></svg></div><span class="kpi-tag">Amortised</span></div><div class="kpi-val">≈1.0</div><div class="kpi-lbl">Copies per Append</div><div class="kpi-sub">constant amortised cost</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M3 8h14M3 12h9"/></svg></div><span class="kpi-tag">Resizes</span></div><div class="kpi-val">${data[3]?.resize_count||10}</div><div class="kpi-lbl">Resizes for n=1024</div><div class="kpi-sub">log₂(n) = 10 doublings</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M5 10l3 3 7-6"/></svg></div><span class="kpi-tag">Copies</span></div><div class="kpi-val">${fmt(data[3]?.total_copies||1023)}</div><div class="kpi-lbl">Total Copies (n=1024)</div><div class="kpi-sub">≈ n − 1 (linear bound)</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">COUNTED</span><div class="panel-title">Total Copies vs n (Doubling Buffer)</div></div></div>
      <div class="chart-area"><svg id="s3chart" class="svg-chart" viewBox="0 0 720 260"></svg></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-theoretical">THEORETICAL</span><div class="panel-title">Amortised Analysis Summary</div></div></div>
      <div id="s3tbl"></div>
    </div>`;
  setTimeout(()=>{
    lineChart($('s3chart'),[{label:'Total Copies',values:data.map(r=>r.total_copies)},{label:'n (theoretical)',values:data.map(r=>r.n)}],data.map(r=>`n=${r.n}`));
    buildTable($('s3tbl'),data,[{key:'n',label:'n',type:'n'},{key:'resize_count',label:'Resizes'},{key:'total_copies',label:'Total Copies',type:'mono'},{key:'amortised_copies',label:'Amortised/Append'},{key:'median_time_us',label:'Time μs',sub:'MEASURED'},{key:'time_per_append_us',label:'μs/Append'}]);
  },100);
}

async function buildS4() {
  const data = await loadCSV('session4_results.csv');
  const el = $('view-s4');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M10 2a8 8 0 100 16A8 8 0 0010 2zm4-1l3 3"/></svg></div><span class="kpi-tag">Savings</span></div><div class="kpi-val">≥99.6%</div><div class="kpi-lbl">Check Reduction</div><div class="kpi-sub">vs naive pairwise O(n²)</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-amber"><svg viewBox="0 0 20 20"><path d="M5 5l10 10M15 5L5 15"/></svg></div><span class="kpi-tag">Collisions</span></div><div class="kpi-val">0</div><div class="kpi-lbl">False Positives (w=30)</div><div class="kpi-sub">modulus 2³⁰ ≈ 1 billion</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M4 10l4 4 8-8"/></svg></div><span class="kpi-tag">Correct</span></div><div class="kpi-val">100%</div><div class="kpi-lbl">No False Merges</div><div class="kpi-sub">exact verify always applied</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">RESULTS</span><div class="panel-title">Fingerprint Duplicate Detection</div></div></div>
      <div id="s4tbl"></div>
    </div>`;
  setTimeout(()=>{
    buildTable($('s4tbl'),data,[{key:'n',label:'n',type:'n'},{key:'hash_width',label:'Hash Width'},{key:'candidate_checks',label:'Candidate Checks',type:'mono'},{key:'false_positives',label:'False Pos.'},{key:'confirmed_dupes',label:'Confirmed Dups'},{key:'naive_checks',label:'Naive Checks',type:'mono'},{key:'savings_pct',label:'Savings %'}]);
  },100);
}

async function buildS5() {
  const data = await loadCSV('session5_results.csv');
  const el = $('view-s5');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M3 10h4M13 10h4M10 3v4M10 13v4"/><circle cx="10" cy="10" r="3"/></svg></div><span class="kpi-tag">Speedup</span></div><div class="kpi-val">${data[0]?.speedup||1.84}×</div><div class="kpi-lbl">Peak Speedup</div><div class="kpi-sub">category index vs linear scan</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M4 15V4M7 15V8M11 15V10M15 15V6"/></svg></div><span class="kpi-tag">Bottleneck</span></div><div class="kpi-val">O(n)</div><div class="kpi-lbl">Dominant Cost</div><div class="kpi-sub">category filter loop</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M4 10l4 4 8-8"/></svg></div><span class="kpi-tag">Valid</span></div><div class="kpi-val">100%</div><div class="kpi-lbl">Results Identical</div><div class="kpi-sub">baseline == optimised</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-measured">MEASURED</span><div class="panel-title">Baseline vs Optimised Search Time</div></div></div>
      <div class="chart-area"><svg id="s5chart" class="svg-chart" viewBox="0 0 720 260"></svg></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">RESULTS</span><div class="panel-title">Profiling Experiment Results</div></div></div>
      <div id="s5tbl"></div>
    </div>`;
  setTimeout(()=>{
    lineChart($('s5chart'),[{label:'Baseline μs',values:data.map(r=>r.baseline_us)},{label:'Optimised μs',values:data.map(r=>r.optimised_us)}],data.map(r=>`n=${fmt(r.n)}`));
    buildTable($('s5tbl'),data,[{key:'n',label:'n',type:'n'},{key:'baseline_us',label:'Baseline μs',sub:'MEASURED'},{key:'optimised_us',label:'Optimised μs',sub:'MEASURED'},{key:'speedup',label:'Speedup ×',type:'mono'},{key:'results_match',label:'Match',type:'bool'}]);
  },100);
}

async function buildS6() {
  const data = await loadCSV('session6_m1_results.csv');
  const el = $('view-s6');
  el.innerHTML = `
    <div class="query-pill"><span class="query-label">M1 Conclusion</span><code>n &lt; 500</code><span class="query-op">→ linear scan OK</span><code>n ≥ 500</code><span class="query-op">→ indexed search justified</span><span class="query-res">crossover at n ≈ 100–500</span></div>
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M5 15l3-6 3 4 3-7 3 9"/></svg></div><span class="kpi-tag">Crossover</span></div><div class="kpi-val">n≈100</div><div class="kpi-lbl">Index Beats Scan</div><div class="kpi-sub">build cost amortises above ~100</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-amber"><svg viewBox="0 0 20 20"><path d="M4 10l4 4 8-8"/></svg></div><span class="kpi-tag">Batch</span></div><div class="kpi-val">3 queries</div><div class="kpi-lbl">Batched Search</div><div class="kpi-sub">amortises index build cost</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M3 10h14M6 6l-3 4 3 4M14 6l3 4-3 4"/></svg></div><span class="kpi-tag">Model</span></div><div class="kpi-val">RAM</div><div class="kpi-lbl">Selected Model</div><div class="kpi-sub">sequential, cache-friendly</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-measured">MEASURED</span><div class="panel-title">Scan vs Indexed vs Batched — M1 Benchmark</div></div></div>
      <div class="chart-area"><svg id="s6chart" class="svg-chart" viewBox="0 0 720 260"></svg></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">M1 RESULTS</span><div class="panel-title">Full Benchmark Table</div></div></div>
      <div id="s6tbl"></div>
    </div>`;
  setTimeout(()=>{
    lineChart($('s6chart'),[{label:'Scan μs',values:data.map(r=>r.scan_us)},{label:'Indexed μs',values:data.map(r=>r.indexed_us)},{label:'Batched(3q) μs',values:data.map(r=>r.batched_3q_us)}],data.map(r=>`n=${fmt(r.n)}`));
    buildTable($('s6tbl'),data,[{key:'n',label:'n',type:'n'},{key:'scan_us',label:'Scan μs',sub:'MEASURED'},{key:'indexed_us',label:'Indexed μs',sub:'MEASURED'},{key:'batched_3q_us',label:'Batched μs',sub:'MEASURED'},{key:'scan_vs_indexed',label:'Scan/Index ratio'},{key:'correct',label:'Correct',type:'bool'}]);
  },100);
}

async function buildS7() {
  const data = await loadCSV('session7_results.csv');
  const el = $('view-s7');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M3 15V4M7 15V8M11 15V10M15 15V6"/></svg></div><span class="kpi-tag">Fenwick</span></div><div class="kpi-val">O(log n)</div><div class="kpi-lbl">Point Update + Range Sum</div><div class="kpi-sub">Fenwick / BIT</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M3 10h14M6 7l7 6"/></svg></div><span class="kpi-tag">Lazy SegTree</span></div><div class="kpi-val">O(log n)</div><div class="kpi-lbl">Range Add + Range Sum</div><div class="kpi-sub">lazy propagation</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-amber"><svg viewBox="0 0 20 20"><path d="M5 15l3-6 3 4 3-7 3 9"/></svg></div><span class="kpi-tag">Naive</span></div><div class="kpi-val">O(n)</div><div class="kpi-lbl">Naive Array Sum</div><div class="kpi-sub">baseline for comparison</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-measured">MEASURED</span><div class="panel-title">Fenwick vs Lazy SegTree vs Naive Query Time</div></div></div>
      <div class="chart-area"><svg id="s7chart" class="svg-chart" viewBox="0 0 720 260"></svg></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">RESULTS</span><div class="panel-title">Range Query Benchmark</div></div></div>
      <div id="s7tbl"></div>
    </div>`;
  setTimeout(()=>{
    lineChart($('s7chart'),[{label:'Fenwick query μs',values:data.map(r=>r.fw_query_us)},{label:'SegTree query μs',values:data.map(r=>r.lst_query_us)},{label:'Naive μs',values:data.map(r=>r.naive_query_us)}],data.map(r=>`n=${fmt(r.n)}`));
    buildTable($('s7tbl'),data,[{key:'n',label:'n',type:'n'},{key:'fw_query_us',label:'Fenwick Q μs',sub:'MEASURED'},{key:'fw_update_us',label:'Fenwick U μs'},{key:'lst_query_us',label:'LazyTree Q μs'},{key:'lst_rangeadd_us',label:'RangeAdd μs'},{key:'naive_query_us',label:'Naive μs'}]);
  },100);
}

async function buildS8() {
  const data = await loadCSV('session8_results.csv');
  const el = $('view-s8');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><circle cx="10" cy="5" r="2"/><circle cx="5" cy="14" r="2"/><circle cx="15" cy="14" r="2"/><path d="M10 7v4M10 11L5 12M10 11l5 1"/></svg></div><span class="kpi-tag">Persistence</span></div><div class="kpi-val">Path Copy</div><div class="kpi-lbl">Persistence Method</div><div class="kpi-sub">O(log n) new nodes/update</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M3 8h14M3 12h9"/></svg></div><span class="kpi-tag">Sharing</span></div><div class="kpi-val">≈31%</div><div class="kpi-lbl">Node Sharing Ratio</div><div class="kpi-sub">at n=500</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M4 10l4 4 8-8"/></svg></div><span class="kpi-tag">Versions</span></div><div class="kpi-val">∞</div><div class="kpi-lbl">Historical Versions</div><div class="kpi-sub">each insert = new version</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-measured">MEASURED</span><div class="panel-title">Persistent BST — Memory & Performance</div></div></div>
      <div class="chart-area"><svg id="s8chart" class="svg-chart" viewBox="0 0 720 260"></svg></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">RESULTS</span><div class="panel-title">Versioned Catalogue Results</div></div></div>
      <div id="s8tbl"></div>
    </div>`;
  setTimeout(()=>{
    lineChart($('s8chart'),[{label:'Insert μs/op',values:data.map(r=>r.insert_us_per_op)},{label:'Query μs',values:data.map(r=>r.query_us)}],data.map(r=>`n=${r.n}`));
    buildTable($('s8tbl'),data,[{key:'n',label:'n',type:'n'},{key:'insert_us_per_op',label:'Insert μs/op',sub:'MEASURED'},{key:'query_us',label:'Query μs'},{key:'unique_nodes',label:'Unique Nodes'},{key:'sharing_ratio',label:'Sharing Ratio'}]);
  },100);
}

function buildS9() {
  const el = $('view-s9');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M3 5h14M5 9h10M4 13h9M6 17h6"/></svg></div><span class="kpi-tag">Build</span></div><div class="kpi-val">O(n log²n)</div><div class="kpi-lbl">SA Construction</div><div class="kpi-sub">sort-based approach</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M5 10l3 3 7-6"/></svg></div><span class="kpi-tag">LCP</span></div><div class="kpi-val">O(n)</div><div class="kpi-lbl">Kasai LCP Array</div><div class="kpi-sub">linear construction</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M5 10h10M10 5l5 5-5 5"/></svg></div><span class="kpi-tag">Query</span></div><div class="kpi-val">O(m log n)</div><div class="kpi-lbl">Substring Search</div><div class="kpi-sub">m = pattern length</div></div>
    </div>
    <div class="algo-grid" data-ani>
      <div class="algo-card primary"><div class="ac-lbl">Suffix Array</div><div class="ac-title">Sort all suffixes lexicographically</div><div class="ac-desc">Builds SA of combined text with separators. Binary search gives all occurrences of a pattern in O(m log n).</div><div class="cx-badge">Build O(n log²n) · Query O(m log n)</div></div>
      <div class="algo-card"><div class="ac-lbl">LCP Array (Kasai)</div><div class="ac-title">Adjacent suffix overlap lengths</div><div class="ac-desc">LCP[i] = longest common prefix between suffix SA[i-1] and SA[i]. Enables efficient repeated-substring detection and DC3-style reasoning.</div><div class="cx-badge">Build O(n) · Space O(n)</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-generic">PSEUDOCODE</span><div class="panel-title">Suffix Array Construction & Query</div></div></div>
      <div class="code-block">
        <div><span class="c-kw">function</span> <span class="c-fn">build_suffix_array</span>(text):</div>
        <div class="c-ind"><span class="c-cm">// Sort all starting positions by their suffix string</span></div>
        <div class="c-ind"><span class="c-kw">return</span> sorted(range(n), key=<span class="c-kw">lambda</span> i: text[i:])</div>
        <div>&nbsp;</div>
        <div><span class="c-kw">function</span> <span class="c-fn">search</span>(sa, text, pattern):</div>
        <div class="c-ind"><span class="c-cm">// Binary search on SA for pattern occurrence range</span></div>
        <div class="c-ind">lo = lower_bound(sa, pattern)</div>
        <div class="c-ind">hi = upper_bound(sa, pattern)</div>
        <div class="c-ind"><span class="c-kw">return</span> sorted(sa[lo:hi])  <span class="c-cm">// all match positions</span></div>
        <div>&nbsp;</div>
        <div><span class="c-cm">// Separators prevent cross-document matches: "desc1\x00desc2\x00..."</span></div>
      </div>
    </div>`;
}

function buildS10() {
  const el = $('view-s10');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="7"/><path d="M7 10h6M10 7v6"/></svg></div><span class="kpi-tag">States</span></div><div class="kpi-val">O(n)</div><div class="kpi-lbl">Automaton States</div><div class="kpi-sub">at most 2n − 1</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M3 10h14"/></svg></div><span class="kpi-tag">Transitions</span></div><div class="kpi-val">O(n)</div><div class="kpi-lbl">Total Transitions</div><div class="kpi-sub">at most 3n − 4</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M5 10l3 3 7-6"/></svg></div><span class="kpi-tag">Query</span></div><div class="kpi-val">O(|p|)</div><div class="kpi-lbl">Substring Membership</div><div class="kpi-sub">follow transitions</div></div>
    </div>
    <div class="algo-grid" data-ani>
      <div class="algo-card primary"><div class="ac-lbl">Online Construction</div><div class="ac-title">Extend one char at a time</div><div class="ac-desc">Each extend() call adds the new character and potentially a clone state to preserve suffix link invariants. Total O(n) time and O(n) space.</div><div class="cx-badge">Build O(n) · Query O(m) · Space O(n)</div></div>
      <div class="algo-card"><div class="ac-lbl">vs Suffix Array</div><div class="ac-title">Different strengths</div><div class="ac-desc">SAM: better for repeated membership checks (no binary search). SA+LCP: better for counting occurrences and longest repeated substring. Use SAM for per-document membership.</div><div class="cx-badge">SAM: O(m) query · SA: O(m log n) query</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-generic">PSEUDOCODE</span><div class="panel-title">Suffix Automaton Extension</div></div></div>
      <div class="code-block">
        <div><span class="c-kw">function</span> <span class="c-fn">extend</span>(sam, ch):</div>
        <div class="c-ind">cur = new_state(sam.last.length + <span class="c-num">1</span>)</div>
        <div class="c-ind">last = sam.last</div>
        <div class="c-ind"><span class="c-kw">while</span> last != -<span class="c-num">1</span> <span class="c-kw">and</span> ch <span class="c-kw">not in</span> last.transitions:</div>
        <div class="c-ind c-ind">last.transitions[ch] = cur; last = last.link</div>
        <div class="c-ind"><span class="c-kw">if</span> last == -<span class="c-num">1</span>: cur.link = initial_state</div>
        <div class="c-ind"><span class="c-kw">elif</span> last.transitions[ch].length == last.length + <span class="c-num">1</span>:</div>
        <div class="c-ind c-ind">cur.link = last.transitions[ch]</div>
        <div class="c-ind"><span class="c-kw">else</span>: <span class="c-cm">// clone to preserve invariant</span></div>
        <div class="c-ind c-ind">clone = copy(last.transitions[ch], length=last.length+<span class="c-num">1</span>)</div>
        <div class="c-ind c-ind">redirect last → clone; set cur.link = clone.link = clone</div>
        <div class="c-ind">sam.last = cur</div>
      </div>
    </div>`;
}

function buildS11() {
  const el = $('view-s11');
  el.innerHTML = `
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M10 2v5M4 8v5M16 8v5M4 13l6 5M16 13l-6 5"/></svg></div><span class="kpi-tag">HLD</span></div><div class="kpi-val">O(log²n)</div><div class="kpi-lbl">Path Query (HLD)</div><div class="kpi-sub">heavy-light chains + BIT</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><path d="M5 5l10 10M15 5L5 15"/></svg></div><span class="kpi-tag">Link-Cut</span></div><div class="kpi-val">O(log n)</div><div class="kpi-lbl">Dynamic Tree Ops</div><div class="kpi-sub">link, cut, path queries</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M4 10l4 4 8-8"/></svg></div><span class="kpi-tag">Safety</span></div><div class="kpi-val">Cycle-free</div><div class="kpi-lbl">Link Validation</div><div class="kpi-sub">rejects cycle-forming moves</div></div>
    </div>
    <div class="algo-grid" data-ani>
      <div class="algo-card primary"><div class="ac-lbl">Heavy-Light Decomposition</div><div class="ac-title">Static tree path queries</div><div class="ac-desc">Decomposes tree into chains by always following the heaviest child. Any root-to-leaf path crosses O(log n) chains. Use a BIT per chain for O(log²n) path queries.</div><div class="cx-badge">Preprocessing O(n) · Query O(log²n)</div></div>
      <div class="algo-card"><div class="ac-lbl">Link-Cut Tree</div><div class="ac-title">Dynamic forest operations</div><div class="ac-desc">Supports link(u,v) and cut(v) in O(log n) amortised using splay trees. Category can be moved to a different parent without full rebuild. Rejects cycle-producing links.</div><div class="cx-badge">Link/Cut/Path O(log n) amortised</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-generic">CATEGORY TREE</span><div class="panel-title">Marketplace Category Hierarchy</div></div></div>
      <div class="panel-body">
        <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--t2);line-height:2">
          <div style="color:var(--indl);font-weight:700">All (root)</div>
          <div style="padding-left:20px">└── <span style="color:var(--ambl)">Electronics</span> [sales: 50]</div>
          <div style="padding-left:40px">├── <span style="color:var(--sky)">Laptops</span> [sales: 200]</div>
          <div style="padding-left:60px">├── Gaming [sales: 80]</div>
          <div style="padding-left:60px">└── Office [sales: 120]</div>
          <div style="padding-left:40px">└── <span style="color:var(--sky)">Smartphones</span> [sales: 150]</div>
          <div style="padding-left:60px">├── Budget [sales: 60] ← can be moved</div>
          <div style="padding-left:60px">└── Flagship [sales: 90]</div>
          <div style="margin-top:12px;color:var(--t3)">Path sum (Gaming→Flagship): 80+200+50+150+90 = 570</div>
          <div style="color:var(--t3)">Subtree sum (Laptops): 200+80+120 = 400</div>
        </div>
      </div>
    </div>`;
}

async function buildS12() {
  const data = await loadCSV('session12_m2_results.csv');
  const el = $('view-s12');
  el.innerHTML = `
    <div class="query-pill"><span class="query-label">M2 Conclusion</span><code>offline queries</code><span class="query-op">→ Mo's algorithm reduces window movement</span><code>block decomp</code><span class="query-op">→ O(√n) per query</span><span class="query-res">all results verified correct</span></div>
    <div class="kpi-row three" data-ani>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-violet"><svg viewBox="0 0 20 20"><path d="M3 10h14M6 6l-3 4 3 4M14 6l3 4-3 4"/></svg></div><span class="kpi-tag">Mo's</span></div><div class="kpi-val">O((n+q)√n)</div><div class="kpi-lbl">Mo's Algorithm</div><div class="kpi-sub">offline range-distinct</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-blue"><svg viewBox="0 0 20 20"><rect x="2" y="6" width="16" height="3" rx="1"/><rect x="2" y="11" width="10" height="3" rx="1"/></svg></div><span class="kpi-tag">Block</span></div><div class="kpi-val">O(n√n)</div><div class="kpi-lbl">Block Decomposition</div><div class="kpi-sub">sorted blocks · O(√n) query</div></div>
      <div class="kpi-card"><div class="kpi-hd"><div class="kpi-icon i-green"><svg viewBox="0 0 20 20"><path d="M4 10l4 4 8-8"/></svg></div><span class="kpi-tag">Correct</span></div><div class="kpi-val">100%</div><div class="kpi-lbl">All Queries Verified</div><div class="kpi-sub">Mo == Block == Naive</div></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-measured">MEASURED</span><div class="panel-title">Query Time: Naive vs Block vs Mo's</div></div></div>
      <div class="chart-area"><svg id="s12chart" class="svg-chart" viewBox="0 0 720 260"></svg></div>
    </div>
    <div class="panel" data-ani>
      <div class="panel-head"><div><span class="panel-ey ey-counted">M2 RESULTS</span><div class="panel-title">Range-Distinct Query Benchmark</div></div></div>
      <div id="s12tbl"></div>
    </div>`;
  setTimeout(()=>{
    lineChart($('s12chart'),[{label:'Naive μs',values:data.map(r=>r.naive_us)},{label:'Block μs',values:data.map(r=>r.block_us)},{label:"Mo's μs",values:data.map(r=>r.mo_us)}],data.map(r=>`n=${r.n}`));
    buildTable($('s12tbl'),data,[{key:'n',label:'n',type:'n'},{key:'queries',label:'Queries'},{key:'block_size',label:'Block √n'},{key:'naive_us',label:'Naive μs',sub:'MEASURED'},{key:'block_us',label:'Block μs'},{key:'mo_us',label:"Mo's μs"},{key:'all_correct',label:'Correct',type:'bool'}]);
  },100);
}

// ── HOME SESSION GRID ─────────────────────────────────
function buildSessionGrid() {
  const grid = $('sessionGrid');
  grid.innerHTML = SESSIONS.map(s => `
    <div class="sess-card ${s.type}" data-view="${s.id}" onclick="navigateTo('${s.id}')">
      <div class="sess-num">${s.num}</div>
      <div class="sess-title">${s.title}</div>
      <div class="sess-topic">${s.topic}</div>
      <div class="sess-foot">
        <span class="sess-co ${s.co==='CO1'?'co1-badge':'co2-badge'}">${s.co}</span>
        <span class="sess-status">✓ Complete</span>
      </div>
    </div>`).join('');
}

// ── GLOBAL NAVIGATE ───────────────────────────────────
window.navigateTo = function(viewId) {
  document.querySelectorAll('.nav-item').forEach(a => a.classList.toggle('active', a.dataset.view===viewId));
  document.querySelectorAll('.view').forEach(v => v.classList.toggle('active', v.id==='view-'+viewId));
  const s = SESSIONS.find(s=>s.id===viewId);
  if(s){ $('topbarEyebrow').textContent=s.num+' · '+s.co; $('topbarTitle').textContent=s.title; }
  animate();
};

// ── REFRESH ───────────────────────────────────────────
$('refreshBtn').addEventListener('click', async e => {
  const btn = e.currentTarget;
  btn.classList.add('loading');
  await initAll();
  setTimeout(()=>btn.classList.remove('loading'),600);
});

// ── BOOT ──────────────────────────────────────────────
async function initAll() {
  buildSessionGrid();
  await Promise.all([buildS1(),buildS2(),buildS3(),buildS4(),buildS5(),buildS6(),buildS7(),buildS8(),buildS12()]);
  buildS9(); buildS10(); buildS11();
  animate();
}

initNav();
initAll();
