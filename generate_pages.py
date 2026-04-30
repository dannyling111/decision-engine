#!/usr/bin/env python3
"""
行业知识决策引擎 - 多页面生成器
为100个案例生成独立的 SEO 友好 HTML 页面
输出到 cases/ 目录
"""
import os, json, re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CASES_DIR = os.path.join(BASE_DIR, "cases")
os.makedirs(CASES_DIR, exist_ok=True)

# ── 数据（Python版，与data.js保持同步）──────────────────────────────
RISK_LABELS = {"low":"低风险","medium":"中风险","high":"高风险"}
RISK_COLORS = {"low":"#22c55e","medium":"#f59e0b","high":"#ef4444"}
RISK_BG     = {"low":"rgba(34,197,94,.15)","medium":"rgba(245,158,11,.15)","high":"rgba(239,68,68,.15)"}
SCORE_DIMS  = ["证据强度","效果幅度","风险等级","成本压力","执行难度","专业依赖度"]

# scores: id -> [证据,效果,风险,成本,执行难度,专业依赖]
SCORES = {
   1:[7,5,5,4,2,5],  2:[8,7,4,3,6,3],  3:[8,8,3,3,6,2],  4:[7,6,3,2,4,4],
   5:[8,7,7,5,5,8],  6:[9,8,8,4,5,9],  7:[6,6,6,7,4,7],  8:[6,7,4,6,7,4],
   9:[7,7,8,7,6,8], 10:[7,7,5,6,4,7], 11:[6,5,4,5,3,7], 12:[7,7,5,5,5,7],
  13:[7,7,4,5,4,5], 14:[9,9,6,4,4,9], 15:[8,7,2,4,3,5], 16:[6,6,7,6,6,4],
  17:[4,5,9,7,8,4], 18:[7,7,4,7,4,6], 19:[6,6,8,9,6,5], 20:[7,7,9,6,4,9],
  21:[5,5,8,6,7,4], 22:[5,4,8,5,7,4], 23:[8,8,6,7,5,5], 24:[7,8,5,5,3,3],
  25:[7,7,6,7,4,9], 26:[6,7,3,5,5,2], 27:[6,7,7,5,8,4], 28:[8,8,2,3,7,2],
  29:[7,7,2,3,6,3], 30:[8,7,2,3,7,2], 31:[6,6,4,6,8,4], 32:[6,7,2,4,7,3],
  33:[6,6,2,2,5,1], 34:[7,7,2,2,6,2], 35:[7,8,2,3,7,2], 36:[5,6,7,5,7,4],
  37:[5,5,6,7,6,3], 38:[5,6,5,4,7,2], 39:[6,6,6,7,6,4], 40:[6,6,4,5,5,4],
  41:[5,6,5,4,5,4], 42:[6,6,4,6,6,4], 43:[5,6,5,6,6,4], 44:[8,8,8,5,4,8],
  45:[8,8,6,3,4,4], 46:[7,7,5,5,6,5], 47:[7,7,5,4,4,8], 48:[5,6,6,8,6,6],
  49:[6,6,4,8,4,3], 50:[6,6,2,6,3,2], 51:[6,7,2,6,4,2], 52:[5,6,3,8,5,4],
  53:[4,4,7,9,3,5], 54:[6,7,4,3,3,2], 55:[6,7,2,3,5,1], 56:[7,6,3,5,8,3],
  57:[6,6,1,4,4,3], 58:[7,7,2,4,7,3], 59:[7,7,2,2,4,2], 60:[6,7,1,2,5,1],
  61:[6,7,7,3,6,6], 62:[5,6,2,3,5,2], 63:[6,7,7,4,7,3], 64:[5,6,5,3,6,5],
  65:[6,6,7,7,6,4], 66:[6,6,6,9,7,5], 67:[6,6,8,9,8,8], 68:[6,6,5,5,7,5],
  69:[6,7,3,3,7,3], 70:[7,8,7,5,4,7], 71:[7,7,8,7,4,9], 72:[6,7,7,6,4,8],
  73:[4,5,5,5,6,2], 74:[5,6,3,4,7,2], 75:[5,6,3,5,4,3], 76:[7,6,2,3,2,1],
  77:[6,5,2,4,4,2], 78:[6,7,1,4,2,2], 79:[5,6,3,3,4,2], 80:[5,5,8,5,7,7],
  81:[6,6,6,6,6,5], 82:[7,8,8,4,5,7], 83:[6,6,2,3,6,3], 84:[5,5,2,3,6,2],
  85:[5,6,4,4,6,3], 86:[6,6,4,5,7,4], 87:[5,6,5,5,5,4], 88:[3,3,9,7,4,4],
  89:[5,6,6,8,5,4], 90:[7,7,4,5,3,6], 91:[7,6,2,2,4,3], 92:[5,6,3,6,4,3],
  93:[6,6,3,6,3,3], 94:[6,6,4,5,3,5], 95:[5,5,2,4,3,2], 96:[7,7,2,4,2,1],
  97:[6,7,3,2,5,2], 98:[7,8,7,5,4,4], 99:[6,6,4,6,4,5],100:[6,7,7,3,6,3],
  # 健康深度 101-120
  101:[9,8,2,3,5,7],102:[9,8,7,6,7,9],103:[7,6,5,5,6,8],104:[8,7,4,5,5,7],
  105:[7,6,4,5,5,5],106:[6,6,4,5,6,5],107:[7,7,5,5,6,7],108:[8,7,4,4,5,6],
  109:[7,6,4,5,5,7],110:[8,7,3,5,4,7],111:[8,7,3,7,4,8],112:[7,7,4,8,7,8],
  113:[7,6,6,9,7,9],114:[8,7,5,6,6,8],115:[7,6,4,5,6,5],116:[8,7,3,4,5,4],
  117:[7,7,2,4,4,5],118:[6,5,3,7,7,8],119:[8,7,4,5,6,7],120:[8,8,5,5,7,6],
  # 金融深度 121-135
  121:[7,7,9,5,8,6],122:[6,7,8,8,9,8],123:[6,6,7,9,7,7],124:[5,7,9,8,8,6],
  125:[5,6,9,4,8,6],126:[7,5,4,4,5,3],127:[6,5,5,7,7,7],128:[7,5,3,4,4,5],
  129:[8,7,3,3,4,5],130:[6,5,7,6,7,6],131:[7,6,5,5,6,6],132:[7,7,5,4,7,5],
  133:[6,7,9,4,7,4],134:[6,5,7,3,5,4],135:[7,7,4,7,7,8],
  # 职业/AI 136-150
  136:[5,7,6,4,8,6],137:[6,7,3,2,5,3],138:[7,7,5,3,6,2],139:[7,6,4,3,5,2],
  140:[7,7,6,3,6,5],141:[6,7,6,5,7,4],142:[6,6,4,4,5,3],143:[5,6,5,3,6,3],
  144:[5,6,4,3,5,3],145:[5,6,5,3,7,5],146:[5,5,5,4,7,4],147:[5,6,5,7,8,5],
  148:[5,6,4,3,5,3],149:[6,7,4,3,5,3],150:[6,7,5,4,7,4],
  # 商业 151-165
  151:[7,7,6,5,8,6],152:[6,6,6,3,7,4],153:[6,6,5,4,5,3],154:[5,5,7,8,7,5],
  155:[5,5,8,8,8,6],156:[7,7,6,7,7,6],157:[7,7,4,3,5,3],158:[6,6,6,6,7,5],
  159:[5,6,7,5,8,4],160:[5,6,6,5,8,3],161:[6,7,5,3,6,3],162:[5,6,4,3,6,3],
  163:[6,6,5,5,7,5],164:[5,5,6,6,9,7],165:[7,7,7,9,9,9],
  # 法律 166-175
  166:[7,7,8,7,8,9],167:[8,7,8,6,7,9],168:[5,5,9,5,8,9],169:[7,7,5,4,6,7],
  170:[6,6,7,9,8,9],171:[7,7,7,6,7,8],172:[7,6,7,6,8,9],173:[7,7,7,6,7,8],
  174:[6,6,6,6,7,8],175:[7,7,7,9,8,9],
  # 消费 176-185
  176:[6,6,7,9,8,4],177:[6,5,5,5,7,3],178:[6,6,5,7,5,3],179:[5,5,5,9,6,4],
  180:[5,6,5,6,7,4],181:[6,6,5,7,5,4],182:[5,5,6,8,7,4],183:[5,6,5,9,5,4],
  184:[5,5,5,9,6,5],185:[4,5,5,7,4,2],
  # 知识 186-195
  186:[6,6,5,6,6,4],187:[5,6,5,6,8,5],188:[6,7,4,3,7,5],189:[6,7,5,4,8,7],
  190:[7,8,9,3,5,6],191:[5,6,4,3,6,4],192:[5,6,5,4,7,5],193:[5,5,4,5,5,3],
  194:[6,7,5,7,8,9],195:[6,7,4,5,8,7],
  # 人际 196-200
  196:[6,6,5,4,7,4],197:[6,6,7,7,8,6],198:[5,4,8,5,8,5],199:[6,6,6,5,7,4],
  200:[5,5,5,4,6,3]
}

# 读取 data.js + data2.js 中的案例数据（用正则提取JSON对象数组）
def load_cases_from_js():
    all_cases = []
    for fname, varname in [("data.js","CASES"), ("data2.js","CASES_EXT")]:
        data_path = os.path.join(BASE_DIR, fname)
        if not os.path.exists(data_path):
            continue
        with open(data_path, encoding="utf-8") as f:
            content = f.read()
        m = re.search(rf'const {varname}\s*=\s*(\[[\s\S]*?\]);', content)
        if not m:
            raise ValueError(f"Cannot find {varname} in {fname}")
        raw = m.group(1)
        raw_fixed = re.sub(r'(\n|\,)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:',
                     lambda mo: mo.group(1) + '"' + mo.group(2) + '":', raw)
        raw_fixed = re.sub(r"'([^'\\]*(?:\\.[^'\\]*)*)'",
                     lambda mo: '"' + mo.group(1).replace('"', '\\"') + '"', raw_fixed)
        try:
            cases = json.loads(raw_fixed)
        except json.JSONDecodeError:
            cases = parse_cases_fallback(content)
        all_cases.extend(cases)
    return all_cases

def parse_cases_fallback(content):
    """Fallback: extract case objects using regex on structured data"""
    cases = []
    # Match each {...} block within CASES array
    blocks = re.findall(r'\{id:\s*(\d+),([\s\S]*?)\}(?=\s*[,\n])', content)
    for (cid, body) in blocks:
        c = {"id": int(cid)}
        def extract(key):
            m = re.search(rf'{key}:\s*"([^"]*)"', body)
            if m: return m.group(1)
            m = re.search(rf"{key}:\s*'([^']*)'", body)
            if m: return m.group(1)
            return ""
        def extract_arr(key):
            m = re.search(rf'{key}:\s*\[([^\]]*)\]', body)
            if not m: return []
            items = re.findall(r'"([^"]*)"', m.group(1))
            if not items:
                items = re.findall(r"'([^']*)'", m.group(1))
            return items
        c["title"]    = extract("title")
        c["category"] = extract("category")
        c["risk"]     = extract("risk")
        c["pain"]     = extract("pain")
        c["solution"] = extract("solution")
        c["verdict"]  = extract("verdict")
        c["tags"]     = extract_arr("tags")
        c["dims"]     = extract_arr("dims")
        c["redFlags"] = extract_arr("redFlags")
        cases.append(c)
    return cases

# ── SVG Radar Generator (Python) ──────────────────────────────────
import math

def build_radar_svg(scores):
    N = len(scores)
    cx, cy, R = 110, 110, 78
    dims = SCORE_DIMS
    parts = []

    # background rings
    for r in [0.25, 0.5, 0.75, 1.0]:
        pts = []
        for i in range(N):
            a = -math.pi/2 + i*(2*math.pi/N)
            pts.append(f"{cx+R*r*math.cos(a):.1f},{cy+R*r*math.sin(a):.1f}")
        parts.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>')
        parts.append(f'<text x="{cx+2}" y="{cy-R*r+3:.1f}" fill="rgba(255,255,255,.2)" font-size="7" font-family="sans-serif">{r*10:.0f}</text>')

    # axis lines
    for i in range(N):
        a = -math.pi/2 + i*(2*math.pi/N)
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+R*math.cos(a):.1f}" y2="{cy+R*math.sin(a):.1f}" stroke="rgba(255,255,255,0.1)" stroke-width="1"/>')

    # score polygon
    spts = []
    for i, v in enumerate(scores):
        a = -math.pi/2 + i*(2*math.pi/N)
        r2 = (v/10)*R
        spts.append(f"{cx+r2*math.cos(a):.1f},{cy+r2*math.sin(a):.1f}")
    parts.append(f'<polygon points="{" ".join(spts)}" fill="rgba(99,102,241,0.22)" stroke="#6366f1" stroke-width="2" stroke-linejoin="round"/>')

    # dots
    for i, v in enumerate(scores):
        a = -math.pi/2 + i*(2*math.pi/N)
        r2 = (v/10)*R
        parts.append(f'<circle cx="{cx+r2*math.cos(a):.1f}" cy="{cy+r2*math.sin(a):.1f}" r="3.5" fill="#a5b4fc"/>')

    # labels
    for i, label in enumerate(dims):
        a = -math.pi/2 + i*(2*math.pi/N)
        lx = cx+(R+20)*math.cos(a)
        ly = cy+(R+20)*math.sin(a)
        anchor = "end" if lx < cx-4 else ("start" if lx > cx+4 else "middle")
        dy = "-0.3em" if ly < cy else ("1em" if ly > cy+4 else "0.35em")
        parts.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" dy="{dy}" fill="#888899" font-size="9.5" font-family="sans-serif">{label}</text>')

    return f'<svg viewBox="0 0 220 220" width="220" height="220" xmlns="http://www.w3.org/2000/svg">{"".join(parts)}</svg>'

# ── Dim bars HTML ──────────────────────────────────────────────────
def build_dim_bars(dims, scores):
    rows = []
    for i, d in enumerate(dims):
        sv = scores[i] if i < len(scores) else None
        if sv is not None:
            color = "#22c55e" if sv >= 7 else ("#f59e0b" if sv >= 5 else "#6366f1")
            bar = f'<div class="dim-bar"><div class="dim-bar-fill" style="width:{sv*10}%;background:{color}"></div></div><span class="dim-score">{sv}</span>'
        else:
            bar = ""
        rows.append(f'<div class="dim-item-row"><span class="dim-name">{d}</span>{bar}</div>')
    return "\n".join(rows)

# ── Related cases ──────────────────────────────────────────────────
def build_related(cases, current_id, category, n=4):
    related = [c for c in cases if c["category"] == category and c["id"] != current_id][:n]
    if not related:
        return ""
    cards = []
    for r in related:
        slug = f'{str(r["id"]).zfill(3)}.html'
        rc = RISK_COLORS.get(r.get("risk","low"), "#22c55e")
        cards.append(f'''<a class="rel-card" href="{slug}">
          <span class="rel-id">#{str(r["id"]).zfill(3)}</span>
          <span class="rel-risk" style="color:{rc}">●</span>
          <span class="rel-title">{r["title"]}</span>
        </a>''')
    return f'<div class="related-section"><h3>同类案例</h3><div class="rel-grid">{"".join(cards)}</div></div>'

# ── Page Template ──────────────────────────────────────────────────
CASE_CSS = """
:root{--bg:#0f0f13;--surface:#17171f;--surface2:#1e1e28;--border:#2a2a38;--text:#e8e8f0;--text-muted:#888899;--accent:#6366f1;--radius:12px;}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0;}
body{background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC",sans-serif;line-height:1.6;}
a{color:var(--accent);text-decoration:none;}
/* topnav */
.topnav{display:flex;align-items:center;gap:16px;padding:12px 24px;background:var(--surface);border-bottom:1px solid var(--border);position:sticky;top:0;z-index:200;}
.topnav-logo{font-weight:800;color:var(--text);font-size:15px;}
.topnav-sep{color:var(--border);}
.topnav a{color:var(--text-muted);font-size:14px;padding:4px 10px;border-radius:6px;transition:all .15s;}
.topnav a:hover{color:var(--text);background:var(--surface2);}
/* case page */
.case-page{max-width:1000px;margin:0 auto;padding:40px 24px 80px;}
.case-breadcrumb{font-size:13px;color:var(--text-muted);margin-bottom:24px;}
.case-breadcrumb a{color:var(--text-muted);}
.case-header{margin-bottom:32px;padding-bottom:24px;border-bottom:1px solid var(--border);}
.case-meta{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:12px;}
.meta-id{font-size:12px;color:var(--text-muted);font-weight:700;}
.meta-cat{font-size:12px;background:var(--surface2);color:var(--text-muted);padding:2px 8px;border-radius:4px;}
.meta-risk{font-size:12px;font-weight:600;padding:2px 10px;border-radius:99px;}
.case-header h1{font-size:clamp(1.5rem,3vw,2.2rem);font-weight:800;margin-bottom:12px;}
.case-tags{display:flex;gap:6px;flex-wrap:wrap;}
.tag{font-size:11px;padding:2px 7px;background:rgba(99,102,241,.1);color:#a5b4fc;border-radius:4px;}
/* layout */
.case-layout{display:grid;grid-template-columns:1fr 280px;gap:32px;align-items:start;}
@media(max-width:768px){.case-layout{grid-template-columns:1fr;}}
.case-main section{margin-bottom:28px;}
.case-main h2{font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--text-muted);margin-bottom:10px;}
.case-main p{font-size:15px;color:var(--text);line-height:1.75;}
.red-flags{list-style:none;display:flex;flex-direction:column;gap:6px;}
.red-flags li{font-size:13px;color:#fca5a5;background:rgba(239,68,68,.08);border:1px solid rgba(239,68,68,.2);padding:7px 12px 7px 28px;border-radius:8px;position:relative;}
.red-flags li::before{content:'⚠';position:absolute;left:10px;}
.verdict-block{border-left:3px solid var(--accent);padding:14px 18px;background:rgba(99,102,241,.08);border-radius:0 10px 10px 0;font-size:15px;font-style:italic;line-height:1.75;}
/* sidebar */
.case-sidebar{display:flex;flex-direction:column;gap:20px;}
.sidebar-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px;}
.sidebar-card h3{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--text-muted);margin-bottom:12px;}
.radar-center{display:flex;justify-content:center;}
/* dim bars */
.dims-list{display:flex;flex-direction:column;gap:6px;}
.dim-item-row{display:flex;align-items:center;gap:8px;background:var(--surface2);border:1px solid var(--border);padding:6px 10px;border-radius:8px;}
.dim-name{font-size:12px;color:var(--text);min-width:76px;flex-shrink:0;}
.dim-bar{flex:1;height:4px;background:var(--border);border-radius:2px;overflow:hidden;}
.dim-bar-fill{height:100%;border-radius:2px;}
.dim-score{font-size:11px;color:var(--text-muted);min-width:14px;text-align:right;}
/* related */
.related-section h3{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--text-muted);margin-bottom:10px;}
.rel-grid{display:flex;flex-direction:column;gap:6px;}
.rel-card{display:flex;align-items:center;gap:8px;background:var(--surface2);border:1px solid var(--border);padding:8px 10px;border-radius:8px;font-size:13px;color:var(--text);transition:border-color .15s;}
.rel-card:hover{border-color:var(--accent);}
.rel-id{color:var(--text-muted);font-size:11px;min-width:32px;}
.rel-risk{font-size:8px;}
.rel-title{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}
/* navigation */
.case-nav-bar{display:flex;gap:12px;justify-content:space-between;padding:20px 0 0;border-top:1px solid var(--border);margin-top:40px;}
.nav-btn{background:var(--surface);border:1px solid var(--border);color:var(--text-muted);padding:8px 16px;border-radius:8px;font-size:13px;transition:all .15s;cursor:pointer;}
.nav-btn:hover{border-color:var(--accent);color:var(--text);}
::-webkit-scrollbar{width:6px;}::-webkit-scrollbar-track{background:var(--bg);}::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px;}
"""

def generate_case_page(c, cases):
    cid = c["id"]
    scores = SCORES.get(cid, [5]*6)
    risk = c.get("risk", "low")
    risk_label = RISK_LABELS[risk]
    risk_color = RISK_COLORS[risk]
    risk_bg = RISK_BG[risk]
    tags_html = "".join(f'<span class="tag">{t}</span>' for t in c.get("tags", []))
    red_flags_html = "".join(f"<li>{f}</li>" for f in c.get("redFlags", []))
    radar_svg = build_radar_svg(scores)
    dim_bars = build_dim_bars(c.get("dims", []), scores)
    related_html = build_related(cases, cid, c.get("category",""), 5)
    max_id = max(c2["id"] for c2 in cases)
    prev_id = cid - 1 if cid > 1 else None
    next_id = cid + 1 if cid < max_id else None
    prev_link = f'<a class="nav-btn" href="{str(prev_id).zfill(3)}.html">← 上一个</a>' if prev_id else '<span></span>'
    next_link = f'<a class="nav-btn" href="{str(next_id).zfill(3)}.html">下一个 →</a>' if next_id else '<span></span>'
    desc = c.get("pain","")[:150].replace('"', '&quot;')
    title_safe = c.get("title","").replace('"','&quot;')

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>#{str(cid).zfill(3)} {c.get("title","")} · 行业决策引擎</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title_safe} · 行业决策引擎">
<meta property="og:description" content="{desc}">
<link rel="canonical" href="{str(cid).zfill(3)}.html">
<style>{CASE_CSS}</style>
</head>
<body>
<nav class="topnav">
  <span class="topnav-logo">决策引擎</span>
  <span class="topnav-sep">|</span>
  <a href="../index.html">200个案例</a>
  <a href="../conflicts.html">冲突矩阵</a>
</nav>
<div class="case-page">
  <div class="case-breadcrumb">
    <a href="../index.html">← 返回列表</a> &nbsp;/&nbsp; {c.get("category","")} &nbsp;/&nbsp; #{str(cid).zfill(3)}
  </div>
  <div class="case-header">
    <div class="case-meta">
      <span class="meta-id">#{str(cid).zfill(3)}</span>
      <span class="meta-cat">{c.get("category","")}</span>
      <span class="meta-risk" style="background:{risk_bg};color:{risk_color}">{risk_label}</span>
    </div>
    <h1>{c.get("title","")}</h1>
    <div class="case-tags">{tags_html}</div>
  </div>

  <div class="case-layout">
    <div class="case-main">
      <section>
        <h2>🎯 深层痛点</h2>
        <p>{c.get("pain","")}</p>
      </section>
      <section>
        <h2>⚙️ 解决方案系统</h2>
        <p>{c.get("solution","")}</p>
      </section>
      <section>
        <h2>🚨 高风险警示</h2>
        <ul class="red-flags">{red_flags_html}</ul>
      </section>
      <section>
        <h2>💡 核心结论</h2>
        <blockquote class="verdict-block">{c.get("verdict","")}</blockquote>
      </section>
      <div class="case-nav-bar">
        {prev_link}
        <a class="nav-btn" href="../index.html">返回列表</a>
        {next_link}
      </div>
    </div>
    <div class="case-sidebar">
      <div class="sidebar-card">
        <h3>📡 多维评分雷达</h3>
        <div class="radar-center">{radar_svg}</div>
      </div>
      <div class="sidebar-card">
        <h3>📊 评估维度</h3>
        <div class="dims-list">{dim_bars}</div>
      </div>
      <div class="sidebar-card">
        {related_html}
      </div>
    </div>
  </div>
</div>
</body>
</html>"""

# ── Main ───────────────────────────────────────────────────────────
def main():
    import sys
    print("Loading cases from data.js ...")
    try:
        cases = load_cases_from_js()
        print(f"Loaded {len(cases)} cases")
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return

    print(f"Output: {CASES_DIR}")
    generated = 0
    for c in cases:
        cid = c.get("id")
        if not cid:
            continue
        filename = f"{str(cid).zfill(3)}.html"
        filepath = os.path.join(CASES_DIR, filename)
        html = generate_case_page(c, cases)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        generated += 1
        if generated % 10 == 0:
            print(f"  -> {generated}/{len(cases)}")

    print(f"DONE: {generated} pages written to cases/")

if __name__ == "__main__":
    main()
