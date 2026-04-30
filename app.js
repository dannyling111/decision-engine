/* ── STATE ── */
let activeCat = 'all';
let activeRisk = 'all';
let searchQuery = '';

/* ── INIT ── */
document.addEventListener('DOMContentLoaded', () => {
  buildCatFilters();
  renderGrid(CASES);
  document.getElementById('totalCount').textContent = CASES.length;
  document.getElementById('catCount').textContent = CATEGORIES.length;
  document.getElementById('searchInput').addEventListener('input', e => {
    searchQuery = e.target.value.toLowerCase();
    applyFilters();
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeModal();
  });
});

/* ── BUILD CATEGORY FILTERS ── */
function buildCatFilters() {
  const container = document.getElementById('catFilters');
  CATEGORIES.forEach(cat => {
    const btn = document.createElement('button');
    btn.className = 'filter-btn';
    btn.dataset.cat = cat;
    btn.textContent = cat;
    btn.addEventListener('click', () => {
      activeCat = cat;
      document.querySelectorAll('[data-cat]').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      applyFilters();
    });
    container.appendChild(btn);
  });
  // wire all-button
  document.querySelector('[data-cat="all"]').addEventListener('click', () => {
    activeCat = 'all';
    document.querySelectorAll('[data-cat]').forEach(b => b.classList.remove('active'));
    document.querySelector('[data-cat="all"]').classList.add('active');
    applyFilters();
  });
  // wire risk buttons
  document.querySelectorAll('.risk-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      activeRisk = btn.dataset.risk;
      document.querySelectorAll('.risk-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      applyFilters();
    });
  });
}

/* ── FILTER LOGIC ── */
function applyFilters() {
  let results = CASES;
  if (activeCat !== 'all') results = results.filter(c => c.category === activeCat);
  if (activeRisk !== 'all') results = results.filter(c => c.risk === activeRisk);
  if (searchQuery) {
    results = results.filter(c =>
      c.title.toLowerCase().includes(searchQuery) ||
      c.pain.toLowerCase().includes(searchQuery) ||
      c.solution.toLowerCase().includes(searchQuery) ||
      c.verdict.toLowerCase().includes(searchQuery) ||
      (c.tags && c.tags.some(t => t.toLowerCase().includes(searchQuery)))
    );
  }
  renderGrid(results);
}

function resetFilters() {
  activeCat = 'all'; activeRisk = 'all'; searchQuery = '';
  document.getElementById('searchInput').value = '';
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  document.querySelector('[data-cat="all"]').classList.add('active');
  document.querySelector('[data-risk="all"]').classList.add('active');
  applyFilters();
}

/* ── RENDER GRID ── */
function renderGrid(cases) {
  const grid = document.getElementById('casesGrid');
  const empty = document.getElementById('emptyState');
  const countEl = document.getElementById('resultCount');
  countEl.textContent = `${cases.length} 个结果`;

  if (cases.length === 0) {
    grid.innerHTML = '';
    empty.style.display = 'block';
    return;
  }
  empty.style.display = 'none';
  grid.innerHTML = cases.map(c => cardHTML(c)).join('');
  grid.querySelectorAll('.case-card').forEach(card => {
    card.addEventListener('click', () => openModal(parseInt(card.dataset.id)));
  });
}

/* ── CARD HTML ── */
function cardHTML(c) {
  const tags = (c.tags || []).slice(0, 3).map(t => `<span class="tag">${t}</span>`).join('');
  return `
<div class="case-card" data-id="${c.id}">
  <div class="card-header">
    <span class="card-id">#${String(c.id).padStart(3,'0')}</span>
    <span class="card-risk risk-${c.risk}">${RISK_LABELS[c.risk]}</span>
  </div>
  <div class="card-title">${c.title}</div>
  <span class="card-cat">${c.category}</span>
  <p class="card-pain">${c.pain}</p>
  <div class="card-tags">${tags}</div>
  <p class="card-verdict">${c.verdict}</p>
</div>`;
}

/* ── RADAR SVG ── */
function buildRadarSVG(scores) {
  const N = scores.length, cx = 110, cy = 110, R = 78;
  const dims = SCORE_DIMS;
  let s = '';

  // background rings
  [0.25, 0.5, 0.75, 1].forEach(r => {
    const pts = dims.map((_,i) => {
      const a = -Math.PI/2 + i*(2*Math.PI/N);
      return `${cx+R*r*Math.cos(a)},${cy+R*r*Math.sin(a)}`;
    }).join(' ');
    s += `<polygon points="${pts}" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>`;
  });
  // ring labels (25/50/75/100)
  [0.25,0.5,0.75,1].forEach(r => {
    s += `<text x="${cx+2}" y="${cy - R*r + 3}" fill="rgba(255,255,255,.2)" font-size="7" font-family="sans-serif">${r*10}</text>`;
  });
  // axis lines
  dims.forEach((_,i) => {
    const a = -Math.PI/2 + i*(2*Math.PI/N);
    s += `<line x1="${cx}" y1="${cy}" x2="${cx+R*Math.cos(a)}" y2="${cy+R*Math.sin(a)}" stroke="rgba(255,255,255,0.1)" stroke-width="1"/>`;
  });
  // score polygon
  const spts = scores.map((v,i) => {
    const a = -Math.PI/2 + i*(2*Math.PI/N);
    const r = (v/10)*R;
    return `${cx+r*Math.cos(a)},${cy+r*Math.sin(a)}`;
  }).join(' ');
  s += `<polygon points="${spts}" fill="rgba(99,102,241,0.22)" stroke="#6366f1" stroke-width="2" stroke-linejoin="round"/>`;
  // score dots
  scores.forEach((v,i) => {
    const a = -Math.PI/2 + i*(2*Math.PI/N);
    const r = (v/10)*R;
    s += `<circle cx="${cx+r*Math.cos(a)}" cy="${cy+r*Math.sin(a)}" r="3.5" fill="#a5b4fc"/>`;
  });
  // dimension labels
  dims.forEach((label,i) => {
    const a = -Math.PI/2 + i*(2*Math.PI/N);
    const lx = cx+(R+20)*Math.cos(a), ly = cy+(R+20)*Math.sin(a);
    const anchor = lx < cx-4 ? 'end' : lx > cx+4 ? 'start' : 'middle';
    const dy = ly < cy ? '-0.3em' : ly > cy+4 ? '1em' : '0.35em';
    s += `<text x="${lx}" y="${ly}" text-anchor="${anchor}" dy="${dy}" fill="#888899" font-size="9.5" font-family="sans-serif">${label}</text>`;
  });
  return `<svg viewBox="0 0 220 220" width="220" height="220" xmlns="http://www.w3.org/2000/svg">${s}</svg>`;
}

/* ── MODAL ── */
function openModal(id) {
  const c = CASES.find(x => x.id === id);
  if (!c) return;

  document.getElementById('mId').textContent = `#${String(c.id).padStart(3,'0')}`;
  document.getElementById('mCat').textContent = c.category;
  const riskEl = document.getElementById('mRisk');
  riskEl.textContent = RISK_LABELS[c.risk];
  riskEl.className = `modal-risk risk-${c.risk}`;
  document.getElementById('mTitle').textContent = c.title;
  document.getElementById('mTags').innerHTML = (c.tags||[]).map(t=>`<span class="tag">${t}</span>`).join('');
  document.getElementById('mPain').textContent = c.pain;
  document.getElementById('mSolution').textContent = c.solution;
  document.getElementById('mDims').innerHTML = (c.dims||[]).map(d=>`<span class="dim-item">${d}</span>`).join('');
  document.getElementById('mRedFlags').innerHTML = (c.redFlags||[]).map(f=>`<li>${f}</li>`).join('');
  document.getElementById('mVerdict').textContent = c.verdict;

  // radar chart
  const scores = SCORES[c.id];
  if (scores && typeof SCORE_DIMS !== 'undefined') {
    document.getElementById('mRadar').innerHTML = buildRadarSVG(scores);
    // add score bars alongside dims
    const dimsEl = document.getElementById('mDims');
    dimsEl.innerHTML = (c.dims||[]).map((d,i) => {
      const sv = scores[i] !== undefined ? scores[i] : null;
      const bar = sv !== null ? `<div class="dim-bar"><div class="dim-bar-fill" style="width:${sv*10}%;background:${sv>=7?'#22c55e':sv>=5?'#f59e0b':'#6366f1'}"></div></div><span class="dim-score">${sv}</span>` : '';
      return `<div class="dim-item-row"><span class="dim-name">${d}</span>${bar}</div>`;
    }).join('');
  }

  const overlay = document.getElementById('modalOverlay');
  overlay.classList.add('open');
  document.body.style.overflow = 'hidden';
}

function closeModal() {
  document.getElementById('modalOverlay').classList.remove('open');
  document.body.style.overflow = '';
}
