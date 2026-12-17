"""Builds ../../pricing.html from prices.py. Run: python3 build_page.py"""
import html, json, pathlib
import prices as P

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAGE = ROOT / "pricing.html"
e = html.escape
gbp = lambda v: f"£{v:,}"


def price(v, unit=""):
    return f"{'From ' if v.get('from') else ''}{gbp(v['price'])}{unit}"


def uk_cell(v):
    note = f"<small>{e(v['uk_note'])}</small>" if v.get("uk_note") else ""
    return f'{P.uk_range(v)}{note}' + "".join(f'<small><a href="{url}" target="_blank" rel="noopener">{e(name)}</a></small>' for name, url in P.uk_links(v))


def rows(group):
    out = ""
    for v in group.values():
        name = e(v["name"]) + (f"<small>{e(v['size'])}</small>" if v.get("size") else "")
        pop = ' <span class="tag mint">Popular</span>' if v.get("popular") else ""
        out += (f"<tr><th>{name}{pop}</th><td>{e(v['desc'])}<small>{e(v['days'])}</small></td>"
                f"<td class=\"uk\">{uk_cell(v)}</td><td class=\"hl\">{price(v)}</td></tr>")
    return out


def table(group, caption):
    return (f'<div class="tbl"><table><caption class="sr">{e(caption)}</caption><thead><tr><th>Service</th><th>What you get</th>'
            f'<th>Typical UK price</th><th class="hl">PDS Creative</th></tr></thead><tbody>{rows(group)}</tbody></table></div>')


pk_cards = ""
for k, p in P.PACKAGES.items():
    sep = P.separate_of_package(p)
    pop = '<span class="tag mint">Most popular</span>' if p.get("popular") else ""
    lines = "".join(f"<li>{e(l)}</li>" for l in p["lines"])
    pk_cards += f"""<article class="panel pk{' pop' if p.get('popular') else ''}">
      <div class="pk-top"><h3>{e(p['name'])}</h3>{pop}</div>
      <p class="small">{e(p['best'])}</p>
      <b class="pr">{price(p)}</b><span class="small">{e(p['days'])}</span>
      <ul>{lines}</ul>
      <div class="row"><span>Booked separately</span><b>{gbp(sep)}</b></div>
      <div class="row ok"><span>You save</span><b>{gbp(sep - p['price'])}</b></div>
      <a class="btn{' btn-prime' if p.get('popular') else ''}" href="#quote" data-pick="{k}">Choose {e(p['name'])}</a>
    </article>"""

care_head = "".join(f"<th{' class=\"hl\"' if c.get('popular') else ''}>{e(c['name'])}<small>{gbp(c['price'])}/month · {e(c['best'])}</small></th>" for c in P.CARE.values())
care_body = "".join("<tr><th>" + e(r) + "</th>" + "".join(f"<td{' class=\"hl\"' if list(P.CARE.values())[j].get('popular') else ''}>{e(v)}</td>" for j, v in enumerate(vals)) + "</tr>" for r, vals in P.CARE_ROWS)
c0 = next(iter(P.CARE.values()))
care_uk = f"UK agencies' support plans start at £{c0['uk'][0]:,}–£{c0['uk'][1]:,} a month (" + ", ".join(f'<a href="{url}" target="_blank" rel="noopener">{e(name)}</a>' for name, url in P.uk_links(c0)) + ")."

terms = "".join(f"<li>{e(t)}</li>" for t in P.TERMS)
used = P.uk_sources_used()
sources = "".join(f'<li><a href="{P.SRC[s][1]}" target="_blank" rel="noopener">{e(P.SRC[s][0])}</a></li>' for s in used)

lo = lambda g: min(v["price"] for v in g.values())
DATA = {
    "audit": {k: {"name": f"{v['name']} ({v['size']})", "price": v["price"]} for k, v in P.AUDIT.items()},
    "auto": {k: {"name": v["name"], "price": v["price"], "from": bool(v.get("from"))} for k, v in P.AUTOMATION.items()},
    "agents": {k: {"name": v["name"], "price": v["price"], "from": bool(v.get("from"))} for k, v in P.AGENTS.items()},
    "care": {k: {"name": f"{v['name']} care plan", "price": v["price"]} for k, v in P.CARE.items()},
    "packages": {k: {"name": p["name"], "price": p["price"], "from": bool(p.get("from")),
                     "parts": [[g, kk] for g, kk in p["parts"]], "care": list(p["care"]) if p["care"] else None}
                 for k, p in P.PACKAGES.items()},
}


def opts(name, group, none_label, multi=False):
    t = "checkbox" if multi else "radio"
    out = "" if multi else f'<label class="opt"><input type="{t}" name="{name}" value="" checked><span><b>{none_label}</b></span></label>'
    for k, v in group.items():
        sub = v.get("size") or v.get("best") or v.get("days", "")
        unit = "/month" if group is P.CARE else ""
        out += f'<label class="opt"><input type="{t}" name="{name}" value="{k}"><span><b>{e(v["name"])}</b><small>{e(sub)}</small><em>{price(v, unit)}</em></span></label>'
    return out


DESC = (f"Fixed UK AI automation prices: AI Growth Audit from {gbp(lo(P.AUDIT))}, automations from {gbp(lo(P.AUTOMATION))}, "
        f"chatbots from {gbp(lo(P.AGENTS))}, care plans from {gbp(lo(P.CARE))} a month. Free AI check.")

def _offer(name, v, unit=None):
    o = {"@type": "Offer", "priceCurrency": "GBP", "price": str(v["price"]),
         "itemOffered": {"@type": "Service", "name": name, "description": v.get("desc") or v.get("best", "")}}
    if unit:
        o["priceSpecification"] = {"@type": "UnitPriceSpecification", "price": str(v["price"]), "priceCurrency": "GBP", "unitText": unit}
    return o

_offers = ([_offer(f'{v["name"]} ({v["size"]})', v) for v in P.AUDIT.values()]
           + [_offer(v["name"], v) for g in (P.AUTOMATION, P.AGENTS) for v in g.values()]
           + [_offer(f'{v["name"]} care plan', v, "MONTH") for v in P.CARE.values()]
           + [_offer(f'{v["name"]} package', {"price": v["price"], "desc": ", ".join(v["lines"])}) for v in P.PACKAGES.values()])
LD = json.dumps([
    {"@context": "https://schema.org", "@type": "OfferCatalog", "name": "PDS Creative AI automation prices", "url": "https://pdscreative.com/pricing",
     "provider": {"@type": "ProfessionalService", "@id": "https://pdscreative.com/#org", "name": "PDS Creative", "url": "https://pdscreative.com/"},
     "itemListElement": _offers},
    {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "PDS Creative", "item": "https://pdscreative.com/"},
        {"@type": "ListItem", "position": 2, "name": "Pricing", "item": "https://pdscreative.com/pricing"}]},
], ensure_ascii=False).replace("</", "<\\/")

PAGE_HTML = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<!-- Generated by tools/pricing/build_page.py from prices.py. Edit prices there, not here. -->
<title>AI Automation Pricing UK | PDS Creative</title>
<meta name="description" content="{e(DESC)}">
<link rel="canonical" href="https://pdscreative.com/pricing">
<meta property="og:url" content="https://pdscreative.com/pricing">
<script type="application/ld+json">{LD}</script>
<meta property="og:type" content="website"><meta property="og:site_name" content="PDS Creative">
<meta property="og:title" content="PDS Creative pricing and packages"><meta property="og:description" content="{e(DESC)}">
<meta name="theme-color" content="#0E1015">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@500;600;700&family=Hanken+Grotesk:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="/site.css">
<style>
.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}}
.p-hero{{padding-block:clamp(48px,7vw,88px) clamp(32px,5vw,56px)}}
.p-hero h1{{margin:16px 0 18px;font-size:clamp(2.2rem,5vw,4rem)}}
.glance{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:32px}}
@media (max-width:900px){{.glance{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media (max-width:480px){{.glance{{grid-template-columns:1fr}}}}
.glance div{{border:1px solid var(--line);border-radius:16px;padding:18px;background:var(--panel)}}
.glance span{{display:block;color:var(--muted);font-size:.86rem}}
.glance b{{display:block;font:600 1.6rem var(--f-display);letter-spacing:-.02em;margin:4px 0}}
.glance div:first-child{{border-color:rgba(157,177,255,.4)}}
.glance div:first-child b{{color:var(--mint)}}
.p-hero .btns{{margin-top:28px}}
.sec{{padding-block:clamp(40px,6vw,72px)}}
.sec .head{{margin-bottom:24px}}
.pk{{display:flex;flex-direction:column;gap:10px}}
.pk.pop{{border-color:var(--mint);box-shadow:0 0 0 1px var(--mint) inset}}
.pk-top{{display:flex;justify-content:space-between;align-items:center;gap:10px}}
.pk .pr{{font:600 2.2rem var(--f-display);letter-spacing:-.03em;margin-top:6px}}
.pk ul{{margin:6px 0;padding-left:18px;color:var(--muted);display:grid;gap:4px}}
.pk .row{{display:flex;justify-content:space-between;border-top:1px solid var(--line);padding-top:8px;font-size:.9rem;color:var(--muted)}}
.pk .row b{{color:var(--fg)}}.pk .row.ok b{{color:var(--mint)}}
.pk .btn{{margin-top:auto}}
td.uk{{color:var(--muted);white-space:nowrap}}
td.uk a{{color:var(--dim)}}
td.hl{{white-space:nowrap;font-size:1.05rem}}
tbody th{{min-width:150px}}
tbody th .tag{{margin-top:6px}}
.free{{display:flex;flex-wrap:wrap;gap:16px 32px;align-items:center;justify-content:space-between;border:1px solid rgba(157,177,255,.35);border-radius:var(--r);padding:22px 26px;background:var(--mint-soft)}}
.free b{{font:600 1.15rem var(--f-display)}}
.free p{{color:var(--muted)}}
/* Quote builder */
.q{{display:grid;grid-template-columns:1.3fr .7fr;gap:24px;align-items:start}}
@media (max-width:960px){{.q{{grid-template-columns:1fr}}.q-sum{{position:static}}}}
.q fieldset{{border:0;margin:0 0 22px;padding:0}}
.q legend{{font:600 1.05rem var(--f-display);margin-bottom:10px}}
.q-opts{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}}
@media (max-width:560px){{.q-opts{{grid-template-columns:1fr}}}}
.opt input{{position:absolute;opacity:0;width:1px;height:1px}}
.opt span{{display:grid;grid-template-columns:1fr auto;gap:2px 12px;padding:14px 16px;border:1px solid var(--line-strong);border-radius:14px;cursor:pointer;background:var(--panel);height:100%}}
.opt b{{color:var(--fg);font-weight:600}}
.opt small{{grid-column:1;color:var(--muted);font-size:.82rem}}
.opt em{{grid-column:2;grid-row:1/span 2;align-self:center;font-style:normal;color:var(--mint);font-weight:600;white-space:nowrap}}
.opt input:checked+span{{border-color:var(--mint);background:var(--mint-soft)}}
.opt input:focus-visible+span{{outline:2px solid var(--mint)}}
.q-sum{{position:sticky;top:88px;display:grid;gap:14px}}
.q-sum ul{{list-style:none;margin:0;padding:0;display:grid;gap:8px;font-size:.92rem}}
.q-sum li{{display:flex;justify-content:space-between;gap:12px;color:var(--muted)}}
.q-sum li b{{color:var(--fg);font-weight:500;white-space:nowrap}}
.q-tot{{display:flex;justify-content:space-between;align-items:baseline;border-top:1px solid var(--line);padding-top:12px}}
.q-tot b{{font:600 1.8rem var(--f-display)}}
.q-tip{{border:1px solid rgba(157,177,255,.35);border-radius:12px;padding:12px 14px;font-size:.9rem;background:var(--mint-soft)}}
.q-tip button{{margin-top:8px;background:none;border:0;color:var(--mint);font:600 .9rem var(--f-body);cursor:pointer;padding:0;text-decoration:underline}}
.q-form{{display:grid;gap:12px;margin-top:6px}}
.terms{{color:var(--muted);display:grid;gap:8px;padding-left:18px}}
</style>
</head>
<body>
<header class="nav" id="nav">
  <div class="wrap">
    <a class="logo" href="/" aria-label="PDS Creative home"><svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="7" fill="#0E1015"/><g fill="none" stroke-linecap="round" stroke-linejoin="round"><path stroke="#9DB1FF" stroke-width="2.4" d="M4.5 10V7.5a3 3 0 0 1 3-3H10M22 4.5h2.5a3 3 0 0 1 3 3V10M27.5 22v2.5a3 3 0 0 1-3 3H22M10 27.5H7.5a3 3 0 0 1-3-3V22"/><path stroke="#EEF0F5" stroke-width="2.8" d="M12 22.5v-13h4.6a4.1 4.1 0 0 1 0 8.2H12"/></g><circle cx="21" cy="21.5" r="1.9" fill="#9DB1FF"/></svg><span class="logo-text"><span class="logo-name">PDS&nbsp;<span style="color:var(--muted);font-weight:500">Creative</span></span><span class="logo-tag">AI Search &amp; Growth</span></span></a>
    <button class="burger" id="burger" aria-label="Open menu" aria-expanded="false" aria-controls="links"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
    <ul class="nav-links" id="links">
      <li><a href="/what-we-can-build">What we can build</a></li>
      <li><a href="#packages">Packages</a></li>
      <li><a href="#care">Care plans</a></li>
      <li><a href="#quote">Build a quote</a></li>
      <li><a href="/pricing" aria-current="page">Pricing</a></li>
      <li><a href="/client-login">Client login</a></li>
    </ul>
    <a class="btn btn-prime nav-cta" href="/book-a-call?src=pricing">Free AI check</a>
  </div>
</header>

<main>
<section class="p-hero">
  <div class="wrap">
    <span class="eyebrow">Pricing &amp; packages · {e(P.EDITION)}</span>
    <h1>Fixed prices. <span class="grad">No day rates, no surprises.</span></h1>
    <p class="lede">Every PDS Creative service has a published, fixed price, shown next to what other UK agencies charge, so a small business can start with AI for less than £800.</p>
    <div class="glance">
      <div><span>Start here</span><b>Free</b><span>30-minute AI Opportunity Check</span></div>
      <div><span>AI Growth Audit</span><b>from {gbp(lo(P.AUDIT))}</b><span>A written plan with costs</span></div>
      <div><span>Workflow automation</span><b>from {gbp(lo(P.AUTOMATION))}</b><span>Live in 5 working days</span></div>
      <div><span>Monthly care plans</span><b>from {gbp(lo(P.CARE))}</b><span>per month</span></div>
    </div>
    <div class="btns">
      <a class="btn btn-prime" href="#quote">Build your quote</a>
      <a class="btn" href="{P.PDF}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>Price list PDF</a>
      <span class="small">Prices exclude VAT where applicable.</span>
    </div>
  </div>
</section>

<section class="sec" id="packages">
  <div class="wrap">
    <div class="head"><span class="eyebrow">Packages</span><h2>The most popular combinations, for less</h2></div>
    <div class="grid3">{pk_cards}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="free"><div><b>{e(P.FREE_CHECK['name'])}: free</b><p>{e(P.FREE_CHECK['desc'])}</p></div><a class="btn btn-prime" href="/book-a-call?src=pricing">Book your free check</a></div>
  </div>
</section>

<section class="sec" id="audit">
  <div class="wrap">
    <div class="head"><span class="eyebrow">Step 1</span><h2>AI Growth Audit</h2><p class="lede">How customers find you on Google and in AI answers, what happens to every enquiry, and what to automate first, with costs and the hours each step should save.</p></div>
    {table(P.AUDIT, "AI audit prices")}
  </div>
</section>

<section class="sec" id="automation">
  <div class="wrap">
    <div class="head"><span class="eyebrow">Step 2</span><h2>Workflow automation</h2><p class="lede">We connect the tools you already use so repetitive work runs on its own.</p></div>
    {table(P.AUTOMATION, "Workflow automation prices")}
  </div>
</section>

<section class="sec" id="agents">
  <div class="wrap">
    <div class="head"><span class="eyebrow">Step 3</span><h2>AI agents &amp; chatbots</h2><p class="lede">AI that answers your customers and does real jobs for your team, with people approving the steps that matter.</p></div>
    {table(P.AGENTS, "AI agent and chatbot prices")}
  </div>
</section>

<section class="sec" id="care">
  <div class="wrap">
    <div class="head"><span class="eyebrow">Step 4</span><h2>Care plans</h2><p class="lede">We watch over everything we build, fix problems fast and keep adding automations as you grow.</p></div>
    <div class="tbl"><table><caption class="sr">Care plan comparison</caption><thead><tr><th>Monthly</th>{care_head}</tr></thead><tbody>{care_body}</tbody></table></div>
    <p class="src" style="margin-top:12px">{care_uk} 3-month minimum, then 30 days' notice.</p>
  </div>
</section>

<section class="sec band alt" id="quote">
  <div class="wrap">
    <div class="head"><span class="eyebrow">Quote builder</span><h2>Build your quote in a minute</h2><p class="lede">Pick what you need and we'll show your total, and whether a package saves you money. Send it to us and we'll confirm within one working day.</p></div>
    <div class="q">
      <div>
        <fieldset><legend>AI Growth Audit</legend><div class="q-opts">{opts("audit", P.AUDIT, "No audit")}</div></fieldset>
        <fieldset><legend>Workflow automation</legend><div class="q-opts">{opts("auto", P.AUTOMATION, "No automation")}</div></fieldset>
        <fieldset><legend>AI agents &amp; chatbots <span class="small">(pick any)</span></legend><div class="q-opts">{opts("agents", P.AGENTS, "", multi=True)}</div></fieldset>
        <fieldset><legend>Care plan</legend><div class="q-opts">{opts("care", P.CARE, "No care plan")}</div></fieldset>
      </div>
      <aside class="panel q-sum" aria-live="polite">
        <h3>Your quote</h3>
        <ul id="qList"><li>Nothing picked yet</li></ul>
        <div class="q-tot"><span>One-off</span><b id="qOne">£0</b></div>
        <div class="q-tot" style="border:0;padding-top:0"><span>Monthly</span><b id="qMon" style="font-size:1.3rem">£0</b></div>
        <div class="q-tip" id="qTip" hidden></div>
        <p class="small">Plus VAT where applicable. Software and AI usage are paid at cost on your own accounts.</p>
        <button class="btn btn-prime" type="button" id="qGo">Send me this quote</button>
        <form class="q-form" id="qForm" name="quote" method="POST" novalidate hidden>
          <input type="hidden" name="_subject" value="New PDS Creative quote request">
          <input type="hidden" name="quote" id="qText">
          <label>Your name<input name="name" autocomplete="name" required></label>
          <label>Email<input name="email" type="email" autocomplete="email" required></label>
          <label>Business name<input name="company" autocomplete="organization"></label>
          <label>Anything we should know?<textarea name="message" style="min-height:80px"></textarea></label>
          <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none">
          <button class="btn btn-prime" type="submit">Send quote request</button>
          <span class="status" id="qStatus" role="status"></span>
        </form>
      </aside>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap grid2">
    <div><h3 style="margin-bottom:12px">The small print, in plain English</h3><ul class="terms">{terms}</ul></div>
    <div><h3 style="margin-bottom:12px">Where the UK prices come from</h3><p class="small" style="margin-bottom:10px">Typical UK prices are published figures from these pages, checked in December 2026.</p><ul class="terms">{sources}</ul></div>
  </div>
</section>
</main>

<footer>
  <div class="wrap">
    <div><b style="color:var(--fg);font-family:var(--f-display)">PDS Creative</b><p style="margin-top:6px">AI SEO, local SEO and AI automation for UK small businesses. Based in Hertfordshire.<br>Pedro de Sousa · <a href="mailto:{P.EMAIL}">{P.EMAIL}</a></p></div>
    <nav aria-label="Footer"><a href="/">Home</a><a href="{P.PDF}">Price list PDF</a><a href="/book-a-call">Book a free AI check</a><a href="/client-login">Client login</a></nav>
  </div>
</footer>

<script>
(function(){{
  const DATA = {json.dumps(DATA, ensure_ascii=False)};
  const $ = id => document.getElementById(id);
  const gbp = v => '£' + v.toLocaleString('en-GB');
  const nav = $('nav'), burger = $('burger');
  burger.addEventListener('click', () => {{ const o = nav.classList.toggle('open'); burger.setAttribute('aria-expanded', o); }});
  $('links').addEventListener('click', e => {{ if(e.target.tagName === 'A'){{ nav.classList.remove('open'); burger.setAttribute('aria-expanded', false); }} }});
  const groups = {{AUDIT:'audit', AUTOMATION:'auto', AGENTS:'agents'}};
  const val = n => (document.querySelector('input[name="' + n + '"]:checked') || {{}}).value || '';
  const agents = () => [...document.querySelectorAll('input[name="agents"]:checked')].map(i => i.value);
  function setPick(k){{
    const p = DATA.packages[k]; if(!p) return;
    document.querySelectorAll('.q input').forEach(i => {{ if(i.type === 'checkbox') i.checked = false; else i.checked = i.value === ''; }});
    p.parts.forEach(([g, key]) => {{ const n = groups[g]; const el = document.querySelector('input[name="' + n + '"][value="' + key + '"]'); if(el) el.checked = true; }});
    if(p.care){{ const el = document.querySelector('input[name="care"][value="' + p.care[0] + '"]'); if(el) el.checked = true; }}
    update();
  }}
  function update(){{
    const items = [];
    const a = val('audit'), w = val('auto'), c = val('care'), ag = agents();
    if(a) items.push([DATA.audit[a].name, DATA.audit[a].price, false]);
    if(w) items.push([DATA.auto[w].name, DATA.auto[w].price, DATA.auto[w].from]);
    ag.forEach(k => items.push([DATA.agents[k].name, DATA.agents[k].price, DATA.agents[k].from]));
    let one = items.reduce((s, i) => s + i[1], 0), from = items.some(i => i[2]);
    const mon = c ? DATA.care[c].price : 0;
    // A selection that matches a package exactly gets the package price; a near match gets a tip.
    let tip = '', careNote = '';
    for(const [k, p] of Object.entries(DATA.packages)){{
      const want = {{audit:a, auto:w}};
      const fits = p.parts.every(([g, key]) => g === 'AGENTS' ? ag.includes(key) : want[groups[g]] === key) && ag.length === p.parts.filter(x => x[0] === 'AGENTS').length;
      if(!fits) continue;
      const careMatch = p.care ? c === p.care[0] : true;
      if(careMatch){{
        const sep = one + (p.care ? DATA.care[p.care[0]].price * p.care[1] : 0);
        items.splice(0, items.length, [p.name + ' package (saves ' + gbp(sep - p.price) + ')', p.price, p.from]);
        one = p.price; from = p.from;
        if(p.care) careNote = 'first ' + p.care[1] + ' months included, then ';
      }} else {{
        const sep = one + DATA.care[p.care[0]].price * p.care[1];
        tip = 'The ' + p.name + ' package covers these and adds ' + p.care[1] + ' months of the ' + DATA.care[p.care[0]].name + ', for ' + gbp(p.price) + ' instead of ' + gbp(sep) + '.' +
          '<br><button type="button" data-pick="' + k + '">Switch to ' + p.name + '</button>';
      }}
      break;
    }}
    $('qList').innerHTML = items.length || c ? items.map(i => '<li><span>' + i[0] + '</span><b>' + (i[2] ? 'from ' : '') + gbp(i[1]) + '</b></li>').join('') + (c ? '<li><span>' + DATA.care[c].name + (careNote ? ' (' + careNote.trim().replace(/, then$/, '') + ')' : '') + '</span><b>' + gbp(mon) + '/mo</b></li>' : '') : '<li>Nothing picked yet</li>';
    $('qOne').textContent = (from ? 'from ' : '') + gbp(one);
    $('qMon').textContent = gbp(mon);
    $('qTip').innerHTML = tip; $('qTip').hidden = !tip;
    $('qText').value = items.map(i => i[0] + ': ' + (i[2] ? 'from ' : '') + gbp(i[1])).concat(c ? [DATA.care[c].name + ": " + (careNote ? "first months included in package, then " : "") + gbp(mon) + "/month"] : []).join('\\n') + '\\nOne-off total: ' + (from ? 'from ' : '') + gbp(one) + (mon ? '\\nMonthly: ' + gbp(mon) : '');
  }}
  document.addEventListener('click', e => {{ const k = e.target.closest('[data-pick]'); if(k){{ setPick(k.dataset.pick); if(k.tagName === 'BUTTON') e.preventDefault(); }} }});
  document.querySelectorAll('.q input').forEach(i => i.addEventListener('change', update));
  update();
  $('qGo').addEventListener('click', () => {{ $('qForm').hidden = false; $('qGo').hidden = true; $('qForm').querySelector('input[name=name]').focus(); }});
  // Quote form: paste your Formspree form address below (formspree.io → New form)
  const FORM_ENDPOINT = 'https://formspree.io/f/myeevwqa';
  $('qForm').addEventListener('submit', e => {{
    e.preventDefault();
    const f = $('qForm').elements, s = $('qStatus');
    if(!f['name'].value.trim() || !/^\\S+@\\S+\\.\\S+$/.test(f['email'].value)){{ s.className = 'status err'; s.textContent = 'Please add your name and a valid email.'; return; }}
    s.className = 'status'; s.textContent = 'Sending…';
    fetch(FORM_ENDPOINT, {{method:'POST', headers:{{'Accept':'application/json'}}, body:new FormData($('qForm'))}})
      .then(r => {{ if(!r.ok) throw new Error(r.status); }})
      .then(() => {{ s.className = 'status ok'; s.textContent = 'Thanks! We\\'ll confirm your quote within one working day.'; }})
      .catch(() => {{ s.className = 'status err'; s.textContent = 'Sorry, that didn\\'t send. Please email {P.EMAIL}.'; }});
  }});
}})();
</script>
</body>
</html>
"""

PAGE.write_text(PAGE_HTML)
print("wrote", PAGE)
