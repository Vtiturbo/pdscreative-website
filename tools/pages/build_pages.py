"""Builds the search landing pages from one template, with prices pulled from ../pricing/prices.py.
Run after any price change: python3 tools/pages/build_pages.py
Writes: ai-growth-audit.html, ai-for-accountants.html, ai-automation-cost-uk.html
"""
import html, json, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "pricing"))
import prices as P  # noqa: E402

e = html.escape
gbp = lambda v: f"£{v:,}"
price = lambda v, u="": f"{'from ' if v.get('from') else ''}{gbp(v['price'])}{u}"
lo = lambda g: min(v["price"] for v in g.values())
UPDATED = "December 2026"
MODIFIED = "2026-12-17"  # ISO date shown to search and AI engines as the last update

LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="7" fill="#0E1015"/><g fill="none" stroke-linecap="round" stroke-linejoin="round"><path stroke="#9DB1FF" stroke-width="2.4" d="M4.5 10V7.5a3 3 0 0 1 3-3H10M22 4.5h2.5a3 3 0 0 1 3 3V10M27.5 22v2.5a3 3 0 0 1-3 3H22M10 27.5H7.5a3 3 0 0 1-3-3V22"/><path stroke="#EEF0F5" stroke-width="2.8" d="M12 22.5v-13h4.6a4.1 4.1 0 0 1 0 8.2H12"/></g><circle cx="21" cy="21.5" r="1.9" fill="#9DB1FF"/></svg>'
TICK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M5 12l5 5 9-10"/></svg>'

CSS = """
.lp-hero{padding-block:clamp(48px,7vw,88px) clamp(32px,5vw,56px)}
.lp-hero h1{margin:16px 0 18px;font-size:clamp(2.1rem,4.6vw,3.6rem)}
.lp-hero .btns{margin-top:26px}
.answer{border-left:3px solid var(--mint);padding:16px 20px;background:var(--panel);border-radius:0 14px 14px 0;font-size:1.05rem;max-width:72ch}
.sec{padding-block:clamp(36px,5vw,64px)}
.sec .head{margin-bottom:22px}
.ticks{list-style:none;margin:0;padding:0;display:grid;gap:12px}
.ticks li{display:flex;gap:12px;align-items:flex-start;color:var(--muted)}
.ticks li b{color:var(--fg)}
.ticks svg{flex:none;width:20px;height:20px;color:var(--mint);margin-top:3px}
.num{counter-reset:n;display:grid;gap:18px}
.num .panel h3{margin-bottom:12px}
.num .panel{counter-increment:n;position:relative;padding-left:64px}
.num .panel::before{content:counter(n);position:absolute;left:20px;top:22px;width:30px;height:30px;border-radius:50%;display:grid;place-items:center;background:var(--mint-soft);color:var(--mint);font:600 .9rem var(--f-mono)}
.num h3{margin-bottom:6px}
.num p{color:var(--muted)}
.cta{display:flex;flex-wrap:wrap;gap:16px 32px;align-items:center;justify-content:space-between;border:1px solid rgba(67,86,224,.25);border-radius:var(--r);padding:24px 28px;background:var(--mint-soft)}
.cta b{font:600 1.2rem var(--f-display)}
.cta p{color:var(--muted)}
td.uk{color:var(--muted)}
td.uk a{color:var(--dim)}
.updated{font:500 .74rem var(--f-mono);color:var(--dim);letter-spacing:.06em;text-transform:uppercase}
"""

DASH_CSS = """
.dash{--bg:#0E1015;--panel:#0F1626;--panel-2:#131B2E;--line:rgba(150,180,240,.12);--line-strong:rgba(150,180,240,.24);--fg:#EAF0FA;--muted:#97A3BA;--dim:#5F6B82;--mint:#9DB1FF;--mint-soft:rgba(157,177,255,.12);--blue:#C9B8FF;--warn:#F2B36B;--link:#9DB1FF}
.dash-sec{padding-block:clamp(28px,4vw,56px)}
.dash{position:relative;background:radial-gradient(900px 420px at 85% -10%,rgba(157,177,255,.10),transparent 60%),radial-gradient(700px 380px at 0% 110%,rgba(201,184,255,.07),transparent 60%),var(--bg);border:1px solid var(--line-strong);border-radius:28px;padding:clamp(14px,2.4vw,28px);display:grid;grid-template-columns:56px 1fr;gap:clamp(14px,2vw,26px);overflow:hidden;color:var(--fg);font-family:var(--f-display);box-shadow:0 30px 80px rgba(0,0,0,.45)}
.dash>*{position:relative;min-width:0}
.d-side{display:flex;flex-direction:column;align-items:center;justify-content:flex-start;align-self:start;gap:20px;padding-right:clamp(10px,1.6vw,22px);border-right:1px solid var(--line)}
.d-logo{width:44px;height:44px;display:block}
.d-logo svg{width:44px;height:44px;display:block}
.d-ico{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;color:var(--muted)}
.d-ico svg{width:21px;height:21px}
.d-ico.on{background:var(--mint-soft);color:var(--mint);box-shadow:inset 0 0 0 1px rgba(67,86,224,.25)}
.d-main{display:grid;gap:clamp(14px,1.8vw,22px)}
.d-top{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.d-top h3{font-size:clamp(1.3rem,2.2vw,1.8rem);font-weight:600;margin-right:auto}
.d-search{flex:0 1 300px;display:flex;align-items:center;gap:10px;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:10px 18px;color:var(--dim);font-size:.92rem}
.d-search svg{width:16px;height:16px;flex:none}
.d-av{width:42px;height:42px;border-radius:50%;background:linear-gradient(135deg,var(--mint),var(--blue));color:#0E1015;display:grid;place-items:center;font-weight:700;font-size:.88rem;flex:none}
.d-tabs{display:flex;align-items:center;gap:8px 22px;flex-wrap:wrap}
.d-tab{display:inline-flex;align-items:center;gap:8px;color:var(--muted);font-size:.95rem;white-space:nowrap}
.d-tab i{font:500 .72rem var(--f-mono);font-style:normal;width:26px;height:26px;border-radius:50%;border:1px solid var(--line-strong);display:grid;place-items:center}
.d-tab.on{color:var(--fg)}
.d-tab.on i{border-color:var(--mint);color:var(--mint);background:var(--mint-soft)}
.d-date{margin-left:auto;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:8px 16px;font:500 .78rem var(--f-mono);color:var(--muted);white-space:nowrap}
.d-row{display:grid;gap:clamp(12px,1.6vw,20px);grid-template-columns:repeat(3,minmax(0,1fr))}
.d-card{border:1px solid var(--line);background:var(--panel);border-radius:var(--r);padding:clamp(16px,1.8vw,22px);color:var(--fg);min-width:0}
.d-card.glow{background:linear-gradient(180deg,rgba(157,177,255,.09),rgba(157,177,255,0) 70%),var(--panel);border-color:rgba(157,177,255,.28)}
.d-card h4{margin:0 0 14px;font:600 clamp(1.02rem,1.4vw,1.2rem)/1.15 var(--f-display);display:flex;justify-content:space-between;gap:10px}
.d-card h4 small{font:500 .68rem var(--f-mono);letter-spacing:.08em;text-transform:uppercase;color:var(--dim);align-self:center;white-space:nowrap}
.d-sum{display:grid;gap:8px}
.d-sum div{display:flex;align-items:center;justify-content:space-between;gap:10px;border-radius:12px;padding:10px 14px;font-weight:500;font-size:.93rem;background:var(--panel-2);border:1px solid var(--line)}
.d-sum div::before{content:"";width:8px;height:8px;border-radius:50%;flex:none;background:var(--dot);box-shadow:0 0 10px var(--dot)}
.d-sum div span{margin-right:auto;color:var(--muted)}
.d-sum b{color:var(--fg);font:600 .86rem var(--f-mono);white-space:nowrap}
.p1{--dot:#9DB1FF}.p2{--dot:#C9B8FF}.p3{--dot:#7FD1B0}.p4{--dot:#F2B36B}.p5{--dot:#FF8F7E}
.d-score{text-align:center}
.d-score .lab{font:500 .7rem var(--f-mono);letter-spacing:.1em;text-transform:uppercase;color:var(--dim)}
.d-score .big{font:700 clamp(2.4rem,4vw,3.2rem)/1 var(--f-display);margin:6px 0 2px;background:linear-gradient(100deg,var(--mint),var(--blue));-webkit-background-clip:text;background-clip:text;color:transparent}
.d-score .big span{font-size:.45em;font-weight:600}
.d-score svg{width:100%;max-width:280px;display:block;margin:6px auto 0}
.d-legend{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 12px;font-size:.78rem;margin-top:8px;color:var(--muted)}
.d-legend i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:0}
.d-tbl{width:100%;border-collapse:collapse;font-size:.9rem}
.d-tbl th,.d-tbl td{border:0;vertical-align:middle}
.d-tbl thead th{background:none;font:500 .68rem var(--f-mono);letter-spacing:.08em;text-transform:uppercase;color:var(--dim);text-align:right;padding:0 0 8px}
.d-tbl th:first-child,.d-tbl td:first-child{text-align:left}
.d-tbl td{padding:8px 0 8px 10px;text-align:right;font-weight:500;white-space:nowrap;color:var(--muted);border-top:1px solid var(--line)}
.d-tbl td:first-child{padding-left:0;display:flex;align-items:center;gap:8px}
.d-tbl td:first-child i{font:600 .62rem var(--f-mono);font-style:normal;width:24px;height:24px;border-radius:50%;background:var(--panel-2);border:1px solid var(--line-strong);display:grid;place-items:center;flex:none;color:var(--muted)}
.d-tbl tr.you td{color:var(--fg);font-weight:700}
.d-tbl tr.you td:first-child i{background:var(--mint-soft);border-color:var(--mint);color:var(--mint)}
.d-tbl .bad,.d-tbl tr.you td.bad{color:#FF8F7E}
.d-kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(10px,1.4vw,16px)}
.d-kpi{background:var(--panel-2);border:1px solid var(--line);border-radius:var(--r);padding:16px 18px}
.d-kpi b{display:block;font-weight:600;font-size:.96rem}
.d-kpi small{display:block;color:var(--dim);font-size:.76rem;margin:2px 0 10px}
.d-kpi .v{display:flex;align-items:flex-end;justify-content:space-between;gap:8px}
.d-kpi .v strong{font:600 1.35rem/1.1 var(--f-display);white-space:nowrap}
.d-kpi .v strong.red{color:#FF8F7E}
.d-kpi .v em{font-style:normal;color:var(--dim);font-size:.75rem;display:block;margin-top:3px}
.pill{border-radius:999px;padding:3px 10px;font:600 .72rem var(--f-mono);white-space:nowrap;color:var(--mint);background:var(--mint-soft);border:1px solid rgba(67,86,224,.25)}
.pill.red{color:#FF8F7E;background:rgba(255,143,126,.1);border-color:rgba(255,143,126,.3)}.pill.amb{color:var(--warn);background:rgba(242,179,107,.1);border-color:rgba(242,179,107,.3)}
.d-grid svg{width:100%;max-width:250px;display:block;margin:0 auto}
.d-q{display:grid;grid-template-columns:minmax(0,1fr);gap:8px}
.d-q div{min-width:0;display:flex;align-items:center;gap:10px;background:var(--panel-2);border:1px solid var(--line);border-radius:12px;padding:8px 12px;font-size:.86rem}
.d-q div span:first-child{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.d-q div em{font:500 .72rem var(--f-mono);font-style:normal;color:var(--dim);white-space:nowrap}
.d-hl{display:flex;align-items:baseline;gap:10px;margin-bottom:12px}
.d-hl strong{font:700 2.4rem/1 var(--f-display)}
.d-hl span{font-size:.85rem;color:var(--muted)}
.d-bar{display:grid;grid-template-columns:92px 1fr 30px;align-items:center;gap:10px;font-size:.84rem;margin-top:9px;color:var(--muted)}
.d-bar div{height:8px;border-radius:999px;background:rgba(150,180,240,.1);overflow:hidden}
.d-bar div i{display:block;height:100%;border-radius:999px}
.d-bar b{text-align:right;color:var(--fg)}
.d-speed{display:flex;gap:10px;margin-top:14px}
.d-speed div{flex:1;background:var(--panel-2);border:1px solid var(--line);border-radius:12px;padding:9px 12px;font-size:.78rem;color:var(--muted)}
.d-speed b{display:block;font:700 1.25rem var(--f-display);color:var(--fg)}
.d-plan{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.d-plan div{background:var(--panel-2);border:1px solid var(--line);border-radius:14px;padding:14px 16px;font-size:.88rem;color:var(--muted)}
.d-plan div b{display:block;font:600 .72rem var(--f-mono);letter-spacing:.08em;text-transform:uppercase;color:var(--mint);margin-bottom:6px}
.d-plan ul{margin:0;padding-left:18px}
.d-gap{margin-top:16px;display:grid;gap:8px}
.d-gap div{display:flex;justify-content:space-between;gap:10px;background:var(--panel-2);border:1px solid var(--line);border-radius:12px;padding:9px 12px;font-size:.86rem;color:var(--muted)}
.d-gap b{white-space:nowrap;color:#FF8F7E;font-family:var(--f-mono)}
.dash-note{display:grid;grid-template-columns:auto 1fr auto;gap:16px 22px;align-items:center;margin-top:22px;border:1px solid rgba(67,86,224,.25);background:var(--mint-soft);border-radius:var(--r);padding:20px 24px}
.dash-note .ic{width:46px;height:46px;border-radius:50%;background:var(--mint);color:#0E1015;display:grid;place-items:center}
.dash-note .ic svg{width:22px;height:22px}
.dash-note b{font:600 1.12rem var(--f-display);display:block;margin-bottom:4px}
.dash-note p{color:var(--muted);margin:0}
.dash-cap{margin-top:10px;text-align:center}
@media (max-width:980px){.d-row{grid-template-columns:1fr 1fr}.d-row .wide{grid-column:1/-1}}
@media (max-width:720px){.dash{grid-template-columns:1fr}.d-side,.d-search,.d-date{display:none}.d-row{grid-template-columns:1fr}.d-plan{grid-template-columns:1fr}.dash-note{grid-template-columns:1fr}.d-kpis{grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:minmax(200px,72%);overflow-x:auto;scrollbar-width:none}.d-kpis::-webkit-scrollbar{display:none}.d-tabs{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.d-tabs::-webkit-scrollbar{display:none}}
"""

def _pt(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy - r * math.sin(a)

def gauge():
    # five AI tools, 36 degrees each, left (180) to right (0)
    cols = ["#9DB1FF", "#B4C2FF", "#C9B8FF", "#F2B36B", "#FF8F7E"]
    labels = ["ChatGPT", "Gemini", "Perplexity", "Claude", "AI Overviews"]
    fills = [1, 1, .55, .25, 0]  # share of answers naming you, for the outer arc
    out = []
    for i in range(5):
        a0, a1 = 180 - i * 36 - 1, 180 - (i + 1) * 36 + 1
        x0, y0 = _pt(150, 150, 118, a0); x1, y1 = _pt(150, 150, 118, a1)
        out.append(f'<path d="M{x0:.1f} {y0:.1f} A118 118 0 0 1 {x1:.1f} {y1:.1f}" stroke="{cols[i]}" stroke-width="40" fill="none" opacity="{.22 + .78 * fills[i]:.2f}"/>')
    out.append('<path d="M70 150 A80 80 0 0 1 230 150 Z" fill="rgba(157,177,255,.10)" stroke="rgba(67,86,224,.25)"/>')
    svg = (f'<svg viewBox="0 0 300 158" aria-hidden="true">{"".join(out)}'
           '<rect x="92" y="98" width="116" height="48" rx="12" fill="#131B2E" stroke="rgba(150,180,240,.24)"/>'
           '<text x="150" y="119" text-anchor="middle" font-size="15" font-weight="700" fill="#EAF0FA" font-family="Instrument Sans,sans-serif">4 of 12</text>'
           '<text x="150" y="137" text-anchor="middle" font-size="10.5" fill="#97A3BA" font-family="Instrument Sans,sans-serif">answers name you</text></svg>')
    legend = "".join(f'<span><i style="background:{c}"></i>{l}</span>' for c, l in zip(cols, labels))
    return svg + f'<div class="d-legend">{legend}</div>'

def mapgrid():
    ranks = [[14, 9, 7, 11, 18], [8, 4, 3, 6, 12], [6, 2, 1, 3, 9], [9, 4, 2, 5, 13], [16, 10, 6, 12, 20]]
    cells = []
    for r, row in enumerate(ranks):
        for c, v in enumerate(row):
            col = "#9DB1FF" if v <= 3 else "#F2B36B" if v <= 10 else "#FF8F7E"
            label = "20+" if v >= 20 else str(v)
            cells.append(f'<circle cx="{22 + c * 39}" cy="{22 + r * 39}" r="15" fill="{col}"/><text x="{22 + c * 39}" y="{26.5 + r * 39}" text-anchor="middle" font-size="12" font-weight="700" fill="#0E1015" font-family="Instrument Sans,sans-serif">{label}</text>')
    return f'<svg viewBox="0 0 200 200" aria-hidden="true">{"".join(cells)}</svg>'

I = {
 "grid": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M9 15v-3M12 15V9M15 15v-5"/></svg>',
 "ai": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 3l2 5.5L19.5 10 14 12l-2 5.5L10 12 4.5 10 10 8.5z"/><path d="M18 16l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 21s-6-5.6-6-11a6 6 0 0 1 12 0c0 5.4-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/></svg>',
 "q": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M5 5h14v10H9l-4 4z"/><path d="M10 9a2 2 0 1 1 2.6 1.9c-.4.2-.6.5-.6 1M12 13.2v.1"/></svg>',
 "health": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M3 12h4l2-5 4 10 2-5h6"/></svg>',
 "vs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="8" cy="9" r="3"/><circle cx="16" cy="9" r="3"/><path d="M3 19c.8-3 2.8-4.5 5-4.5s4.2 1.5 5 4.5M11 19c.8-3 2.8-4.5 5-4.5s4.2 1.5 5 4.5"/></svg>',
 "plan": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="4" y="5" width="16" height="15" rx="3"/><path d="M8 3v4M16 3v4M4 10h16M8 14h3"/></svg>',
 "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4-4"/></svg>',
 "lock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="5" y="10" width="14" height="10" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>',
}

def kpi(title, sub, val, prev, pill, cls="", vcls=""):
    return f'<div class="d-kpi"><b>{title}</b><small>{sub}</small><div class="v"><div><strong class="{vcls}">{val}</strong><em>{prev}</em></div><span class="pill {cls}">{pill}</span></div></div>'

def dashboard():
    side = "".join(f'<span class="d-ico{" on" if k == "grid" else ""}">{I[k]}</span>' for k in ["grid", "ai", "pin", "q", "health", "vs", "plan"])
    tabs = "".join(f'<span class="d-tab{" on" if n == 1 else ""}"><i>0{n}</i>{t}</span>' for n, t in enumerate(["Overview", "AI search", "Google", "Questions", "Website", "Competitors"], 1))
    qs = [("Teeth whitening cost?", "880/mo", "No", "red"), ("Saturday emergency dentist?", "590/mo", "No", "red"),
          ("NHS patients?", "480/mo", "Yes", ""), ("Is Invisalign worth it?", "390/mo", "Part", "amb"), ("How long is a crown?", "260/mo", "Yes", "")]
    qhtml = "".join(f'<div><span>{q}</span><em>{n}</em><span class="pill {c}" style="flex:none">{a}</span></div>' for q, n, a, c in qs)
    return f"""
<section class="dash-sec" aria-labelledby="dash-h">
  <div class="wrap">
    <div class="head" style="margin-bottom:22px"><span class="eyebrow">Your results</span><h2 id="dash-h">Every finding, in one dashboard</h2><p class="lede">All five parts of the audit come back as one clear dashboard, not a 60-page PDF. Here's what yours looks like.</p></div>
    <div class="dash" role="img" aria-label="Example AI Growth Audit dashboard showing a summary, an AI visibility score, a competitor comparison, Google rankings, backlinks and a 90-day plan">
      <div class="d-side"><span class="d-logo">{LOGO}</span>{side}</div>
      <div class="d-main">
        <div class="d-top"><h3>Audit dashboard</h3><span class="d-search">{I['search']}Search your audit</span><span class="d-av">YB</span></div>
        <div class="d-tabs">{tabs}<span class="d-date">Audit · 17 Dec 2026</span></div>
        <div class="d-row">
          <div class="d-card"><h4>Summary</h4><div class="d-sum">
            <div class="p1"><span>AI answers naming you</span><b>4 / 12</b></div>
            <div class="p2"><span>Google phrases tracked</span><b>48</b></div>
            <div class="p3"><span>Questions you answer</span><b>9 / 20</b></div>
            <div class="p4"><span>Website issues</span><b>27</b></div>
            <div class="p5"><span>Backlink gap</span><b>42 sites</b></div></div></div>
          <div class="d-card glow d-score"><h4>AI visibility <small>5 AI tools</small></h4><div class="lab">Your score</div><div class="big">38<span>/100</span></div>{gauge()}</div>
          <div class="d-card wide"><h4>Competitors <small>side by side</small></h4>
            <table class="d-tbl"><thead><tr><th>Business</th><th>AI</th><th>Reviews</th><th>Links</th></tr></thead><tbody>
              <tr class="you"><td><i>You</i>Your business</td><td class="bad">4</td><td>63</td><td class="bad">6</td></tr>
              <tr><td><i>A</i>Competitor A</td><td>10</td><td>212</td><td>48</td></tr>
              <tr><td><i>B</i>Competitor B</td><td>7</td><td>154</td><td>31</td></tr>
              <tr><td><i>C</i>Competitor C</td><td>5</td><td>88</td><td>19</td></tr></tbody></table>
            <div class="d-gap"><div><span>Phrases they rank for, you don't</span><b>23</b></div><div><span>Sites linking to them, not you</span><b>42</b></div></div></div>
        </div>
        <div class="d-kpis">
          {kpi("Average AI position", "when you're named", "3rd", "Competitor A: 1st", "Behind", "red", "red")}
          {kpi("Top 10 on Google", "phrases on page one", "11 / 48", "mobile, in your town", "+3 easy wins", "amb")}
          {kpi("Search Console clicks", "last 90 days", "1,240", "38,900 impressions", "+12%")}
          {kpi("Google profile", "completeness", "71%", "no replies to 9 reviews", "Fix", "amb")}
          {kpi("Sites linking to you", "backlinks", "6", "Competitor A: 48", "−42", "red", "red")}
          {kpi("Your 90-day plan", "ranked by payback", "6 steps", "first: fix 4 critical issues", "Ready")}
        </div>
      </div>
    </div>
    <p class="src dash-cap">Example data for an imaginary dental practice. Your dashboard shows your own business, your town and your real competitors.</p>
    <div class="dash-note"><span class="ic">{I['lock']}</span><div><b>It stays in your client dashboard</b><p>Your results don't disappear into an inbox. They stay in your private client dashboard, opened with your own access code, so you can come back to them, track the fixes and share them with your team at any time.</p></div><a class="btn" href="/client-login">Client login</a></div>
  </div>
</section>
"""

# The navy four-step audit walkthrough (moved from the homepage on 18 Dec 2026). Plain string, not an f-string.
WALKTHROUGH = '<section class="band dark hiw" id="audit-walkthrough" aria-labelledby="hiw-title">\n  <div class="wrap">\n    <div class="head"><span class="eyebrow" style="color:#9DB1FF">How the AI Growth Audit works</span><h2 id="hiw-title">Our AI audit finds what\'s holding you back, in four steps</h2><p class="lede">You can test your own phone and contact form. What you can\'t see is how Google and AI tools like ChatGPT see you, and why they recommend someone else. That\'s what the audit shows you.</p><span class="hiw-tag">Example below: "Harbour &amp; Lane Accountants", a made-up practice. Figures are for illustration.</span></div>\n    <div class="hiw-steps">\n      <div class="hiw-step">\n        <div><span class="hiw-num">1</span><h3>Do Google and AI recommend you?</h3><p>We ask Google, ChatGPT, Gemini and Perplexity the questions your customers ask, and see who they name. Often it\'s your competitors.</p></div>\n        <div class="hiw-demo" role="img" aria-label="Example: an AI tool asked for the best accountant in St Albans names three competitors and not the example practice">\n          <div class="hiw-q"><span class="hiw-typed">Who\'s the best accountant in St Albans?</span></div>\n          <div class="hiw-answer"><div>1. A competitor down the road</div><div>2. A national chain</div><div>3. Another local firm</div><div class="hiw-missing">Harbour &amp; Lane: not mentioned</div></div>\n        </div>\n      </div>\n      <div class="hiw-step">\n        <div><span class="hiw-num">2</span><h3>What are customers asking, and do you answer it?</h3><p>We find the questions people ask most about your kind of business on Google and AI tools, then check whether your website and Google profile answer them. AI tools quote the businesses that do.</p></div>\n        <div class="hiw-demo" role="img" aria-label="Example: four common customer questions and whether the example practice answers each on its website: no, no, yes, no">\n          <div class="hiw-bar"><span>How much does an accountant cost?</span><div class="hiw-track"><div class="hiw-fill" style="--w:100%"></div></div><b>No</b></div>\n          <div class="hiw-bar"><span>Do I need an accountant as a sole trader?</span><div class="hiw-track"><div class="hiw-fill" style="--w:74%"></div></div><b>No</b></div>\n          <div class="hiw-bar"><span>Can you do my tax return?</span><div class="hiw-track"><div class="hiw-fill" style="--w:58%"></div></div><b>Yes</b></div>\n          <div class="hiw-bar"><span>Do you work with Xero?</span><div class="hiw-track"><div class="hiw-fill" style="--w:41%"></div></div><b>No</b></div>\n          <div class="hiw-callout">3 of the 4 most-asked questions go unanswered.</div>\n        </div>\n      </div>\n      <div class="hiw-step">\n        <div><span class="hiw-num">3</span><h3>How do you compare with your competitors?</h3><p>We put you side by side with the businesses Google and AI recommend instead: reviews, Google profile, the questions they answer, and the websites that link to them. Those links (backlinks) are a big reason AI tools trust a business, so you get a list of where to get mentioned too.</p></div>\n        <div class="hiw-demo" role="img" aria-label="Example: the practice compared with its top competitor on AI mentions, reviews, profile, websites linking to it and questions answered">\n          <div class="hiw-row"><small>Named by AI tools</small><div class="hiw-track"><div class="hiw-fill" style="--w:0%"></div></div><span>You 0 of 4 · them 3 of 4</span></div>\n          <div class="hiw-row"><small>Google reviews</small><div class="hiw-track"><div class="hiw-fill" style="--w:9%"></div></div><span>You 14 · them 152</span></div>\n          <div class="hiw-row"><small>Google profile complete</small><div class="hiw-track"><div class="hiw-fill" style="--w:55%"></div></div><span>You 55% · them 100%</span></div>\n          <div class="hiw-row"><small>Sites linking to you</small><div class="hiw-track"><div class="hiw-fill" style="--w:12%"></div></div><span>You 6 · them 48</span></div>\n          <div class="hiw-row"><small>Questions answered</small><div class="hiw-track"><div class="hiw-fill" style="--w:25%"></div></div><span>You 1 · them 9</span></div>\n          <div class="hiw-callout">The gap is fixable, and now you know where it is.</div>\n        </div>\n      </div>\n      <div class="hiw-step">\n        <div><span class="hiw-num">4</span><h3>Your plan, ranked by payback</h3><p>You get a short, plain-English plan: the fixes that pay back fastest first. Then Growth Autopilot keeps you moving every month.</p></div>\n        <div class="hiw-demo" role="img" aria-label="Example plan: three fixes in order, then Growth Autopilot every month">\n          <ul class="hiw-plan">\n            <li><i>1</i><span>Answer the top customer questions on your site</span><small>Week 1</small></li>\n            <li><i>2</i><span>Complete your Google profile and ask for reviews</span><small>Week 2</small></li>\n            <li><i>3</i><span>Get listed where AI tools look</span><small>Week 3</small></li>\n            <li class="hiw-auto"><i>↻</i><span>Growth Autopilot: check, fix, publish, report</span><small>Monthly</small></li>\n          </ul>\n        </div>\n      </div>\n    </div>\n\n    <div class="btns hiw-cta"><a class="btn btn-prime" href="/book-a-call">See where you stand: free AI audit <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a><span class="small">30 minutes. We\'ll show you what Google and AI say about you today.</span></div>\n  </div>\n</section>\n<script>\n/* Audit walkthrough: play each part as it scrolls into view. Without JS everything shows. */\n(function(){\n  var sec = document.getElementById(\'audit-walkthrough\');\n  if(!sec || !(\'IntersectionObserver\' in window)) return;\n  sec.classList.add(\'hiw-ready\');\n  var io = new IntersectionObserver(function(es){\n    es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add(\'in\'); io.unobserve(e.target); } });\n  }, {threshold:.25});\n  sec.querySelectorAll(\'.hiw-step,.hiw-reveal\').forEach(function(el){ io.observe(el); });\n})();\n</script>'


def page(slug, title, desc, body, faqs, schema_extra=None):
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "PDS Creative", "item": "https://pdscreative.com/"},
              {"@type": "ListItem", "position": 2, "name": title.split(" | ")[0], "item": f"https://pdscreative.com/{slug[:-5]}"}]}]
    ld.append({"@context": "https://schema.org", "@type": "WebPage", "name": title.split(" | ")[0], "description": desc,
               "url": f"https://pdscreative.com/{slug[:-5]}", "dateModified": MODIFIED, "inLanguage": "en-GB",
               "isPartOf": {"@type": "WebSite", "@id": "https://pdscreative.com/#website", "url": "https://pdscreative.com/"},
               "publisher": {"@type": "ProfessionalService", "@id": "https://pdscreative.com/#org", "name": "PDS Creative", "url": "https://pdscreative.com/"},
               "author": {"@type": "Person", "@id": "https://pdscreative.com/#pedro", "name": "Pedro de Sousa"}})
    if schema_extra:
        ld.append(schema_extra)
    faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<!-- Generated by tools/pages/build_pages.py. Edit there, not here. -->
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="https://pdscreative.com/{slug[:-5]}">
<meta property="og:type" content="article"><meta property="og:site_name" content="PDS Creative">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="https://pdscreative.com/{slug[:-5]}">
<meta name="theme-color" content="#EEF0F5">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:locale" content="en_GB">
<meta property="og:image" content="https://pdscreative.com/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="PDS Creative: get found on Google and AI search">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/site.css?v=20261218c">
<style>{CSS}</style>
</head>
<body>
<header class="nav" id="nav">
  <div class="wrap">
    <a class="logo" href="/" aria-label="PDS Creative home">{LOGO}<span class="logo-text"><span class="logo-name">PDS&nbsp;<span style="color:var(--muted);font-weight:500">Creative</span></span><span class="logo-tag">AI Search &amp; Growth</span></span></a>
    <button class="burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="links"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    <ul class="nav-links" id="links">
      <li><a href="/">Home</a></li>
      <li><a href="/ai-growth-audit"{' aria-current="page"' if slug == 'ai-growth-audit.html' else ''}>AI Growth Audit</a></li>
      <li><a href="/growth-autopilot">Growth Autopilot</a></li>
      <li><a href="/what-we-can-build">What we can build</a></li>
      <li><a href="/pricing">Pricing</a></li>
      <li><a href="/faq">FAQ</a></li>
      <li><a href="/client-login">Client login</a></li>
    </ul>
    <a class="btn btn-prime nav-cta" href="/book-a-call?src={slug.split('.')[0]}">Free AI audit</a>
  </div>
</header>
<main>
{body}
<section class="sec band alt">
  <div class="wrap" style="max-width:880px">
    <div class="head"><span class="eyebrow">FAQ</span><h2>Common questions</h2></div>
    {faq_html}
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="cta"><div><b>Book your free 30-minute AI audit</b><p>A snapshot of what ChatGPT and Google say about you, and three quick wins. No obligation.</p></div><a class="btn btn-prime" href="/book-a-call?src={slug.split('.')[0]}">Book your free AI audit</a></div>
  </div>
</section>
</main>
<footer>
  <div class="wrap">
    <div><b style="color:var(--fg);font-family:var(--f-display)">PDS Creative</b><p style="margin-top:6px">AI SEO agency, local SEO and AI automation for UK small businesses. Based in Hertfordshire.<br>Pedro de Sousa · <a href="mailto:{P.EMAIL}">{P.EMAIL}</a></p></div>
    <nav aria-label="Footer"><a href="/">Home</a><a href="/ai-growth-audit">AI Growth Audit</a><a href="/ai-for-accountants">AI for accountants</a><a href="/ai-automation-cost-uk">AI automation costs UK</a><a href="/pricing">Pricing</a><a href="/book-a-call">Book a free AI audit</a></nav>
  </div>
</footer>
<script>
(function(){{
  const nav = document.getElementById('nav'), b = document.getElementById('burger');
  b.addEventListener('click', () => {{ const o = nav.classList.toggle('open'); b.setAttribute('aria-expanded', o); }});
}})();
</script>
<script src="/freecheck.js?v=20261218b" defer></script>
<!-- Chatbot paused until it is fully working. To turn it back on, remove this comment wrapper: <script src="/chat.js?v=20261217b" defer></script> -->
</body>
</html>
"""


def ticks(items):
    return '<ul class="ticks">' + "".join(f"<li>{TICK}<span>{i}</span></li>" for i in items) + "</ul>"


# ---------- AI Growth Audit ----------
A = P.AUDIT
audit_body = f"""
<section class="lp-hero">
  <div class="wrap">
    <span class="eyebrow">AI Growth Audit · AI visibility audit</span>
    <h1>See how Google and AI <span class="grad">see your business</span></h1>
    <p class="lede">You can test your own phone and contact form. What you can't see is whether ChatGPT and Google recommend you, what your customers are asking, and why a competitor gets named instead. The AI Growth Audit shows you, then tells you exactly what to fix.</p>
    <div class="btns"><a class="btn btn-prime" href="/book-a-call?src=ai-growth-audit">Start with a free AI audit</a><a class="btn" href="/pricing#audit">Audit prices</a></div>
  </div>
</section>
{WALKTHROUGH}
{"<style>"+DASH_CSS+"</style>"}{dashboard()}
<section class="sec">
  <div class="wrap">
    <div class="head"><span class="eyebrow">What we check</span><h2>Everything the audit checks, in five parts</h2><p class="lede">We use professional SEO and AI search data tools, and a person checks every finding before it goes in your report.</p></div>
    <ul aria-label="The audit in numbers" style="list-style:none;margin:0 0 28px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px"><li style="background:var(--alt);border-radius:16px;padding:14px 18px;min-width:0"><b style="display:block;font-size:1.5rem;font-weight:800;letter-spacing:-.02em;color:var(--fg)">6</b><span style="color:var(--muted);font-size:.9rem">AI tools tested</span></li><li style="background:var(--alt);border-radius:16px;padding:14px 18px;min-width:0"><b style="display:block;font-size:1.5rem;font-weight:800;letter-spacing:-.02em;color:var(--fg)">30+</b><span style="color:var(--muted);font-size:.9rem">real customer questions</span></li><li style="background:var(--alt);border-radius:16px;padding:14px 18px;min-width:0"><b style="display:block;font-size:1.5rem;font-weight:800;letter-spacing:-.02em;color:var(--fg)">25-point</b><span style="color:var(--muted);font-size:.9rem">Google Maps grid</span></li><li style="background:var(--alt);border-radius:16px;padding:14px 18px;min-width:0"><b style="display:block;font-size:1.5rem;font-weight:800;letter-spacing:-.02em;color:var(--fg)">100+</b><span style="color:var(--muted);font-size:.9rem">website checks</span></li><li style="background:var(--alt);border-radius:16px;padding:14px 18px;min-width:0"><b style="display:block;font-size:1.5rem;font-weight:800;letter-spacing:-.02em;color:var(--fg)">Top 5</b><span style="color:var(--muted);font-size:.9rem">competitors compared</span></li><li style="background:var(--alt);border-radius:16px;padding:14px 18px;min-width:0"><b style="display:block;font-size:1.5rem;font-weight:800;letter-spacing:-.02em;color:var(--fg)">5</b><span style="color:var(--muted);font-size:.9rem">working days to deliver</span></li></ul>
    <div class="num">
      <div class="panel"><h3>Found in AI search: do AI tools recommend you?</h3>
        {ticks(["We ask 6 AI tools (ChatGPT, Gemini, Claude, Perplexity, Google's AI Overviews and AI Mode) 30+ real questions your customers ask, and record whether you're named, in what position and how you're described",
                "Every website each AI answer quotes, in ranked order, so you know which sources AI tools trust in your area",
                "The prompts people actually type into AI tools about your kind of business",
                "Whether AI tools' crawlers (ChatGPT, Claude, Perplexity and Google's AI) are allowed to read your website"])}</div>
      <div class="panel"><h3>Found on Google: where you show up today</h3>
        {ticks(["The search phrases that bring in customers, with monthly searches, how hard each is to rank for and the Google results behind each one",
                "Where you rank for each phrase today, on mobile and desktop, in your own town",
                "Where you appear on Google Maps across your area, point by point on a 25-point map grid",
                "Your Google Business Profile: categories, completeness, photos, reviews and your replies",
                "With your read-only permission, your Google Search Console: clicks, impressions, the searches that show you and the pages Google has indexed"])}</div>
      <div class="panel"><h3>Asked: what customers want to know</h3>
        {ticks(["The questions people ask most about your kind of business on Google and AI tools, with how often each is searched",
                "Whether your website and Google profile answer each one. AI tools quote the businesses that do."])}</div>
      <div class="panel"><h3>Website health: can Google and AI read your site?</h3>
        {ticks(["Over 100 technical checks, each issue sorted by how serious it is: broken links, missing or duplicate page titles and descriptions, redirect chains, canonical tags, pages Google can't index and structured data",
                "Page speed and experience on mobile and desktop, measured with Google Lighthouse",
                "A site health score, so you can see it rise once the fixes are done"])}</div>
      <div class="panel"><h3>Compared: why competitors get picked</h3>
        {ticks(["Your top 5 competitors side by side: reviews, Google profile, the questions they answer and their service pages",
                "Their estimated search traffic, the phrases they rank for that you don't, and their best-performing pages",
                "Their backlinks, meaning the websites that link to them, and which of those sites don't link to you",
                "Your own backlinks: who links to you, links won or lost, and any spammy links worth removing"])}</div>
    </div>
  </div>
</section>
<section class="sec">
  <div class="wrap grid2" style="align-items:start">
    <div><div class="head"><span class="eyebrow">What you get</span><h2>A plan you can act on</h2></div>
    {ticks(["<b>AI visibility scorecard:</b> you against your competitors in each AI tool",
            "<b>Google ranking snapshot:</b> your positions today, including the map grid",
            "<b>Question map:</b> which customer questions you answer and which you don't",
            "<b>Website health report:</b> every technical issue, most serious first",
            "<b>Competitor comparison and backlink gap list:</b> where they beat you, and the sites to get mentioned on",
            "<b>Your audit dashboard</b>, kept online in your private client area",
            "<b>90-day plan</b> with fixed prices for each step, whether you build it with us or not",
            "<b>A walkthrough call</b> to go through it together"])}</div>
    <div class="panel"><h3 style="margin-bottom:10px">Price</h3>
      <p style="color:var(--muted)">{e(A['small']['size'])}: <b style="color:var(--fg)">{gbp(A['small']['price'])}</b> · {e(A['small']['days'])}<br>{e(A['team']['size'])}: <b style="color:var(--fg)">{gbp(A['team']['price'])}</b> · {e(A['team']['days'])}</p>
      <p class="small" style="margin-top:12px">Fixed price, excluding VAT. Not ready for a full audit? The free 30-minute AI audit includes a quick snapshot of what ChatGPT and Google say about you.</p>
      <div class="btns" style="margin-top:16px"><a class="btn btn-prime" href="/book-a-call?src=ai-growth-audit">Book a free AI audit</a></div></div>
  </div>
</section>
"""
audit_faqs = [
    ("What is an AI visibility audit?", "An AI visibility audit checks whether AI tools such as ChatGPT, Gemini, Perplexity and Google's AI Overviews mention or recommend your business when people ask for what you sell, how they describe you, and which competitors they name instead. It then sets out what to fix."),
    ("How is this different from a marketing audit?", "A typical marketing audit looks at your website and adverts. The AI Growth Audit looks at what you can't see for yourself: whether AI tools like ChatGPT recommend you, the questions customers ask about your kind of business, and how you compare with the competitors those tools name instead."),
    ("Do you need access to our systems?", "Mostly no. Nearly everything comes from public data about you and your competitors. The one exception is optional: read-only access to your Google Search Console, so we can see the searches that already show your site. We never need passwords."),
    ("How long does it take?", f"About a week for businesses with up to 10 staff and about two weeks for 11 to 50 staff."),
]
audit_service = {"@context": "https://schema.org", "@type": "Service", "name": "AI Growth Audit", "serviceType": "AI visibility and local search audit",
                 "provider": {"@type": "ProfessionalService", "@id": "https://pdscreative.com/#org", "name": "PDS Creative", "url": "https://pdscreative.com/"}, "areaServed": "United Kingdom",
                 "offers": {"@type": "Offer", "price": str(A['small']['price']), "priceCurrency": "GBP"}}

# ---------- AI for accountants ----------
acc_body = """
<section class="lp-hero">
  <div class="wrap">
    <span class="eyebrow">AI for accountants · UK accountancy practices</span>
    <h1>AI for accountants: <span class="grad">less chasing, more advising</span></h1>
    <p class="lede">There are plenty of AI tools for accountants. The hard part is joining them up with your practice software, your inbox and your clients. We build the automations around the tools you already use, such as Xero, QuickBooks and Sage, with a person checking anything that goes to a client.</p>
    <div class="btns"><a class="btn btn-prime" href="/book-a-call?src=accountants">Book a free AI audit for your practice</a></div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="head"><span class="eyebrow">What we automate</span><h2>The jobs that eat a practice's week</h2></div>
    <div class="grid3">
      <div class="panel card"><h3>Client onboarding</h3><p>One form for new clients; engagement letters, ID and anti-money-laundering documents requested, tracked and filed automatically.</p></div>
      <div class="panel card"><h3>Records chasing</h3><p>Polite, scheduled reminders for missing records before each deadline, stopping as soon as the documents arrive.</p></div>
      <div class="panel card"><h3>Inbox triage</h3><p>An AI assistant sorts client email, drafts replies to routine questions for you to approve, and flags what needs a partner.</p></div>
      <div class="panel card"><h3>New enquiries</h3><p>Every enquiry gets a same-day reply, the right questions, and a discovery call booked in your diary.</p></div>
      <div class="panel card"><h3>Data capture</h3><p>Receipts, invoices and statements read and posted into your bookkeeping software for review.</p></div>
      <div class="panel card"><h3>Being found</h3><p>We check what Google and ChatGPT say when someone in your area asks for an accountant, and fix what's missing.</p></div>
    </div>
  </div>
</section>
<section class="sec">
  <div class="wrap grid2" style="align-items:start">
    <div><div class="head"><span class="eyebrow">Safeguards</span><h2>Built for client confidentiality</h2></div>
    """ + ticks(["A data-processing agreement with your practice, and UK GDPR built in",
                 "Client data is never used to train AI models",
                 "A person approves anything sent to a client",
                 "Everything is built in your own accounts, so you own it"]) + """</div>
    <div class="panel"><h3 style="margin-bottom:10px">How to start</h3><p style="color:var(--muted)">Book a free 30-minute AI audit. We'll ask how your practice runs and send three quick wins. If it makes sense, the AI Growth Audit maps every job and gives you a fixed-price plan.</p><div class="btns" style="margin-top:16px"><a class="btn btn-prime" href="/book-a-call?src=accountants">Book a free AI audit</a><a class="btn" href="/ai-growth-audit">About the audit</a></div></div>
  </div>
</section>
"""
acc_faqs = [
    ("Which AI is best for accountants?", "There isn't one best tool. Most practices already have AI features in Xero, QuickBooks, Sage or their practice management software. The bigger gains come from connecting those tools to your inbox, client portal and diary so routine work runs on its own."),
    ("Is it safe to use AI with client data?", "It can be, with the right setup: business-grade AI services that don't train on your data, a data-processing agreement, access limited to what each automation needs, and a person reviewing anything sent to a client."),
    ("Can ChatGPT do my accounting?", "No. AI can draft, sort, summarise and read documents, but a qualified person should review anything that affects a client's tax or accounts. We build automations that save the admin time around that work."),
]

# ---------- Cost guide ----------
rows = ""
for g, items in (("AI Growth Audit", P.AUDIT), ("Workflow automation", P.AUTOMATION), ("AI agents & chatbots", P.AGENTS)):
    for v in items.values():
        rows += (f"<tr><th>{e(v['name'])}{('<small>' + e(v['size']) + '</small>') if v.get('size') else ''}</th>"
                 f"<td class=\"uk\">{P.uk_range(v)}{('<small>' + e(v['uk_note']) + '</small>') if v.get('uk_note') else ''}" + "".join(f'<small><a href="{url}" target="_blank" rel="noopener">{e(name)}</a></small>' for name, url in P.uk_links(v)) + "</td>"
                 f"<td class=\"hl\">{price(v)}</td></tr>")
c0 = next(iter(P.CARE.values()))
care = " / ".join(gbp(c["price"]) for c in P.CARE.values())
cost_body = f"""
<section class="lp-hero">
  <div class="wrap">
    <span class="eyebrow">AI automation cost UK · {UPDATED}</span>
    <h1>How much does AI automation cost in the UK?</h1>
    <p class="answer">UK agencies' published starting prices for one automation range from {P.uk_range(P.AUTOMATION['quick'])}; a website chatbot costs {e(P.AGENTS['chatbot']['uk_note'])}; and support plans start at £{c0['uk'][0]:,}–£{c0['uk'][1]:,} a month. PDS Creative's fixed prices start at {gbp(lo(P.AUTOMATION))} for one automation, with care plans from {gbp(lo(P.CARE))} a month.</p>
    <p class="updated" style="margin-top:14px">Updated {UPDATED} · Prices exclude VAT</p>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="head"><span class="eyebrow">Price comparison</span><h2>Typical UK prices and ours</h2><p class="lede">Typical UK prices are UK agencies' own published prices, checked on their websites in December 2026 and linked in each row.</p></div>
    <div class="tbl"><table><thead><tr><th>Service</th><th>Typical UK price</th><th class="hl">PDS Creative</th></tr></thead><tbody>{rows}
      <tr><th>Monthly support / care plan</th><td class="uk">£{c0['uk'][0]:,}–£{c0['uk'][1]:,} a month{"".join(f'<small><a href="{url}" target="_blank" rel="noopener">{e(name)}</a></small>' for name, url in P.uk_links(c0))}</td><td class="hl">{care} a month</td></tr>
    </tbody></table></div>
  </div>
</section>
<section class="sec">
  <div class="wrap grid2" style="align-items:start">
    <div><div class="head"><span class="eyebrow">What changes the price</span><h2>Four things that drive cost</h2></div>
    {ticks(["<b>How many tasks</b> you automate, and how many tools they connect",
            "<b>How much judgement</b> the AI needs: sorting email is cheaper than drafting quotes",
            "<b>Data sensitivity:</b> UK hosting and extra checks add cost",
            "<b>Ongoing support:</b> tools change, so automations need looking after"])}</div>
    <div><div class="head"><span class="eyebrow">Running costs</span><h2>The bills after the build</h2></div>
    <p class="lede">{e(P.TERMS[3])}</p></div>
  </div>
</section>
"""
cost_faqs = [
    ("How much does an AI automation agency charge?", f"UK agencies' published starting prices for one automation range from {P.uk_range(P.AUTOMATION['quick'])}, and support plans start at £{c0['uk'][0]:,}–£{c0['uk'][1]:,} a month. PDS Creative charges {gbp(P.AUTOMATION['quick']['price'])} for one automation and {care} a month for care plans."),
    ("How much do AI automations cost to run each month?", P.TERMS[3]),
    ("Is AI automation worth it for a small business?", "It is worth it when the hours saved are worth more than the build and running costs. Start with one job that eats the most time, measure the hours saved for a month, then decide on the next."),
    ("Why do quotes vary so much?", "Agencies price differently: some charge day rates, some fixed prices, some monthly subscriptions. Ask for a fixed price, the software costs you'll pay on top, and who owns the accounts."),
]

PAGES = [
    ("ai-growth-audit.html", "AI Growth Audit: AI Visibility & Automation | PDS Creative",
     "See whether ChatGPT and Google recommend you, what customers ask, and why competitors get named instead. A fixed-price AI visibility audit for UK businesses.",
     audit_body, audit_faqs, audit_service),
    ("ai-for-accountants.html", "AI for Accountants UK: Practice Automation | PDS Creative",
     "AI automation for UK accountancy practices: onboarding, records chasing, inbox triage and data capture, built around Xero, QuickBooks and Sage.",
     acc_body, acc_faqs, None),
    ("ai-automation-cost-uk.html", f"AI Automation Cost UK: {UPDATED[-4:]} Price Guide | PDS Creative",
     "UK AI automation costs compared: typical agency prices for audits, workflows, chatbots and AI agents, with sources, plus PDS Creative's fixed prices.",
     cost_body, cost_faqs, None),
]

for slug, title, desc, body, faqs, extra in PAGES:
    (ROOT / slug).write_text(page(slug, title, desc, body, faqs, extra))
    print("wrote", slug)
