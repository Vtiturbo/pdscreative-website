"""Writes pricelist.html (3 A4 pages) from prices.py. Then run `node render.js` to make ../../PDS-Pricing-and-Packages.pdf."""
import html, pathlib
import prices as P

HERE = pathlib.Path(__file__).resolve().parent
e = html.escape
gbp = lambda v: f"£{v:,}"
FONT = "node_modules/@fontsource"


def price(v, unit=""):
    return f"{'From ' if v.get('from') else ''}{gbp(v['price'])}{unit}"


def uk(v):
    # Kept short so each page fits: the full notes are on the website's pricing page.
    rng = e(v["uk_short"]) if v.get("uk_short") else P.uk_range(v)
    names = [name for name, _ in P.uk_links(v)]
    who = ", ".join(names) if len(names) <= 2 else f"{len(names)} UK agencies"
    return f"{rng}<small>{e(who)}</small>"


def table(group):
    rows = ""
    for v in group.values():
        name = e(v["name"]) + (f"<small>{e(v['size'])}</small>" if v.get("size") else "") + ('<span class="pop">Popular</span>' if v.get("popular") else "")
        rows += f"<tr><th>{name}</th><td>{e(v['desc'])}</td><td class='t'>{e(v['days'].replace('Live in ', ''))}</td><td class='uk'>{uk(v)}</td><td class='lw'>{price(v)}</td></tr>"
    return (f"<table><colgroup><col style='width:21%'><col><col style='width:13%'><col style='width:17%'><col style='width:13%'></colgroup>"
            f"<thead><tr><th>Service</th><th>What you get</th><th>Live in</th><th>Typical UK</th><th class='lw'>PDS Creative</th></tr></thead><tbody>{rows}</tbody></table>")


LOGO = """<svg viewBox="0 0 32 32" width="34" height="34"><rect width="32" height="32" rx="7" fill="#0E1015"/><g fill="none" stroke-linecap="round" stroke-linejoin="round"><path stroke="#9DB1FF" stroke-width="2.4" d="M4.5 10V7.5a3 3 0 0 1 3-3H10M22 4.5h2.5a3 3 0 0 1 3 3V10M27.5 22v2.5a3 3 0 0 1-3 3H22M10 27.5H7.5a3 3 0 0 1-3-3V22"/><path stroke="#EEF0F5" stroke-width="2.8" d="M12 22.5v-13h4.6a4.1 4.1 0 0 1 0 8.2H12"/></g><circle cx="21" cy="21.5" r="1.9" fill="#9DB1FF"/></svg>"""


def foot(n):
    return f"<div class='foot'><span>PDS Creative · AI SEO, local SEO and AI automation</span><span>{P.EMAIL} · {P.SITE}</span><span>Page {n} of 3</span></div>"


lo = lambda g: min(v["price"] for v in g.values())
pk = ""
for p in P.PACKAGES.values():
    sep = P.separate_of_package(p)
    lines = "".join(f"<li>{e(l)}</li>" for l in p["lines"])
    pk += f"""<div class="pk{' hot' if p.get('popular') else ''}">{'<span class="pop">Most popular</span>' if p.get('popular') else ''}
      <b class="n">{e(p['name'])}</b><span class="best">{e(p['best'])}</span>
      <b class="pr">{price(p)}</b><span class="best">{e(p['days'])}</span><ul>{lines}</ul>
      <div class="row"><span>Booked separately</span><b>{gbp(sep)}</b></div>
      <div class="row ok"><span>You save</span><b>{gbp(sep - p['price'])}</b></div></div>"""

care_head = "".join(f"<th class='{'lw' if c.get('popular') else ''}'>{e(c['name'])}<small>{gbp(c['price'])}/month</small></th>" for c in P.CARE.values())
care_body = "".join("<tr><th>" + e(r) + "</th>" + "".join(f"<td class='{'hotc' if list(P.CARE.values())[j].get('popular') else ''}'>{e(v)}</td>" for j, v in enumerate(vals)) + "</tr>" for r, vals in P.CARE_ROWS)
c0 = next(iter(P.CARE.values()))
terms = "".join(f"<li>{e(t)}</li>" for t in P.TERMS)
used = P.uk_sources_used()
sources = "".join(f"<li><b>{e(P.SRC[s][0])}</b> {e(P.SRC[s][1])}</li>" for s in used)

fonts = "".join(
    f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('{FONT}/{pkg}/files/{pkg}-latin-{w}-normal.woff2') format('woff2')}}"
    for fam, pkg, ws in [("Instrument Sans", "instrument-sans", [500, 600, 700]), ("Hanken Grotesk", "hanken-grotesk", [400, 500, 600]), ("JetBrains Mono", "jetbrains-mono", [400, 500])]
    for w in ws)

DOC = f"""<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>PDS Creative pricing and packages</title><style>
{fonts}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font:10pt/1.45 'Hanken Grotesk',sans-serif;color:#1A2236;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:210mm;height:297mm;padding:14mm 14mm 0;position:relative;overflow:hidden;page-break-after:always;background:#fff}}
.page:last-child{{page-break-after:auto}}
.top{{display:flex;justify-content:space-between;align-items:center;margin-bottom:6mm}}
.brand{{display:flex;align-items:center;gap:9px;font:600 15pt 'Instrument Sans';letter-spacing:-.02em;color:#0E1015}}
.brand .bt{{display:flex;flex-direction:column;line-height:1.05}}
.brand .tag{{font:600 6.5pt 'Hanken Grotesk';letter-spacing:.14em;text-transform:uppercase;color:#5F6B82;margin-top:2px}}
.ed{{font:500 7.5pt 'JetBrains Mono';letter-spacing:.12em;text-transform:uppercase;color:#5F6B82}}
.hero{{background:#0E1015;color:#EAF0FA;border-radius:14px;padding:9mm 10mm;margin-bottom:7mm;background-image:radial-gradient(60% 120% at 100% 0,rgba(157,177,255,.22),transparent 60%)}}
.hero h1{{font:600 25pt/1.04 'Instrument Sans';letter-spacing:-.03em;margin:0 0 4mm}}
.hero h1 span{{color:#9DB1FF}}
.hero p{{margin:0;color:#B6C1D6;max-width:150mm}}
.tiles{{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-top:6mm}}
.tiles div{{border:1px solid rgba(150,180,240,.22);border-radius:10px;padding:3mm 3.5mm}}
.tiles span{{display:block;font-size:7.5pt;color:#97A3BA}}
.tiles b{{display:block;font:600 14pt 'Instrument Sans';color:#fff;margin-top:1mm}}
.tiles div:first-child b{{color:#9DB1FF}}
h2{{font:600 15pt 'Instrument Sans';letter-spacing:-.02em;margin:0 0 1.5mm;color:#0E1015}}
.sub{{color:#5F6B82;margin:0 0 3mm}}
.eb{{font:500 7pt 'JetBrains Mono';letter-spacing:.14em;text-transform:uppercase;color:#5568D8;display:block;margin-bottom:1.5mm}}
.pks{{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}}
.pk{{border:1px solid #D7DEEA;border-radius:12px;padding:4.5mm;display:flex;flex-direction:column;gap:1mm;position:relative}}
.pk.hot{{border:1.6px solid #5568D8;background:#F4F6FF}}
.pk .n{{font:600 12pt 'Instrument Sans'}}
.pk .best{{color:#5F6B82;font-size:8.5pt}}
.pk .pr{{font:600 20pt 'Instrument Sans';letter-spacing:-.03em;margin-top:1.5mm}}
.pk ul{{margin:2mm 0;padding-left:4.5mm;display:grid;gap:.6mm;font-size:9pt}}
.pk .row{{display:flex;justify-content:space-between;border-top:1px solid #E4E9F2;padding-top:1.5mm;font-size:8.5pt;color:#5F6B82}}
.pk .row b{{color:#1A2236}}.pk .row.ok b{{color:#4152C4}}
.pop{{display:block;font:500 6.5pt 'JetBrains Mono';letter-spacing:.1em;text-transform:uppercase;color:#4152C4;border:1px solid #5568D8;border-radius:99px;padding:.4mm 2mm;width:max-content;margin-top:1mm}}
.pk>.pop{{position:absolute;top:4.5mm;right:4.5mm;margin:0}}
.free{{display:flex;justify-content:space-between;align-items:center;gap:6mm;border:1px solid #5568D8;background:#F4F6FF;border-radius:12px;padding:4.5mm 5.5mm;margin:6mm 0}}
.free b{{font:600 11.5pt 'Instrument Sans'}}
.free p{{margin:.5mm 0 0;color:#3D4A63;font-size:9pt}}
.free .cta{{flex:none;background:#0E1015;color:#9DB1FF;border-radius:99px;padding:2.2mm 4.5mm;font-weight:600;font-size:9pt}}
table{{width:100%;border-collapse:collapse;font-size:8.6pt;margin-bottom:5mm}}
th,td{{text-align:left;vertical-align:top;padding:2mm 2.5mm;border-bottom:1px solid #E4E9F2}}
thead th{{font:500 6.8pt 'JetBrains Mono';letter-spacing:.1em;text-transform:uppercase;color:#5F6B82;background:#F4F6FA;border-bottom:0}}
thead th:first-child{{border-radius:6px 0 0 6px}}thead th:last-child{{border-radius:0 6px 6px 0}}
tbody th{{font-weight:600;font-size:9pt}}
th small,td small{{display:block;color:#5F6B82;font-weight:400;font-size:7.6pt}}
td.t{{color:#3D4A63}}
td.uk{{color:#5F6B82}}
td.lw,th.lw{{color:#4152C4;font-weight:700}}
td.lw{{font:700 10.5pt 'Instrument Sans';white-space:nowrap}}
thead th.lw small{{color:#4152C4}}
td.hotc{{background:#F4F6FF;font-weight:600}}
.how{{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;margin-bottom:6mm}}
.how div{{border-top:2px solid #D7DEEA;padding-top:2.5mm;font-size:8.6pt;color:#3D4A63}}
.how div:first-child{{border-color:#5568D8}}
.how b{{display:block;font:600 10pt 'Instrument Sans';color:#0E1015;margin-bottom:.8mm}}
.how i{{font:500 7pt 'JetBrains Mono';color:#5568D8;font-style:normal;display:block;margin-bottom:1mm}}
.two{{display:grid;grid-template-columns:1.25fr 1fr;gap:7mm}}
ul.sm{{margin:0;padding-left:4mm;display:grid;gap:1.2mm;font-size:8.4pt;color:#3D4A63}}
ul.src{{list-style:none;padding:0;margin:0;display:grid;gap:1mm;font-size:7.4pt;color:#5F6B82;word-break:break-all}}
ul.src b{{color:#1A2236;word-break:normal}}
h3{{font:600 11pt 'Instrument Sans';margin:0 0 2.5mm;color:#0E1015}}
.note{{font-size:7.8pt;color:#5F6B82;margin:-2.5mm 0 5mm}}
.end{{margin-top:6mm;background:#0E1015;color:#EAF0FA;border-radius:12px;padding:5mm 6mm;display:flex;justify-content:space-between;align-items:center;gap:6mm}}
.end b{{font:600 12pt 'Instrument Sans'}}
.end p{{margin:.8mm 0 0;color:#B6C1D6;font-size:9pt}}
.end .cta{{flex:none;background:#9DB1FF;color:#04120E;border-radius:99px;padding:2.4mm 5mm;font-weight:600;font-size:9pt}}
.foot{{position:absolute;left:14mm;right:14mm;bottom:8mm;display:flex;justify-content:space-between;font-size:7.4pt;color:#7A869C;border-top:1px solid #E4E9F2;padding-top:2.5mm}}
</style></head><body>

<section class="page">
  <div class="top"><div class="brand">{LOGO}<span class="bt"><span>PDS Creative</span><span class="tag">AI Search &amp; Growth</span></span></div><span class="ed">Pricing &amp; packages · {e(P.EDITION)}</span></div>
  <div class="hero">
    <h1>Get found on Google and ChatGPT. <span>Stay ahead every month.</span></h1>
    <p>AI SEO and local SEO for UK small businesses. We check whether Google and AI tools like ChatGPT recommend you or your competitors, fix what's holding you back, and build the automations and chatbots that save your team time. Fixed, published prices, shown next to what UK agencies charge.</p>
    <div class="tiles">
      <div><span>Start here</span><b>Free</b><span>30-minute AI check</span></div>
      <div><span>AI Growth Audit</span><b>from {gbp(lo(P.AUDIT))}</b><span>Written plan with costs</span></div>
      <div><span>Workflow automation</span><b>from {gbp(lo(P.AUTOMATION))}</b><span>Live in 5 working days</span></div>
      <div><span>Care plans</span><b>from {gbp(lo(P.CARE))}</b><span>per month</span></div>
    </div>
  </div>
  <span class="eb">Packages</span><h2>The most popular combinations, for less</h2><p class="sub">Each package costs less than booking its parts separately.</p>
  <div class="pks">{pk}</div>
  <div class="free"><div><b>{e(P.FREE_CHECK['name'])}: free</b><p>{e(P.FREE_CHECK['desc'])}</p></div><span class="cta">{P.SITE}/book-a-call</span></div>
  {foot(1)}
</section>

<section class="page">
  <div class="top"><div class="brand">{LOGO}<span class="bt"><span>PDS Creative</span><span class="tag">AI Search &amp; Growth</span></span></div><span class="ed">Services</span></div>
  <span class="eb">Step 1</span><h2>AI Growth Audit</h2><p class="sub">Whether Google and AI tools recommend you, what customers ask, and why competitors get picked instead.</p>
  {table(P.AUDIT)}
  <span class="eb">Step 2</span><h2>Workflow automation</h2><p class="sub">We connect the tools you already use so repetitive work runs on its own.</p>
  {table(P.AUTOMATION)}
  <span class="eb">Step 3</span><h2>AI agents &amp; chatbots</h2><p class="sub">AI that answers your customers and does real jobs for your team, with people approving the steps that matter.</p>
  {table(P.AGENTS)}
  <p class="note">Typical UK prices are published figures from the sources on page 3, checked December 2026.</p>
  {foot(2)}
</section>

<section class="page">
  <div class="top"><div class="brand">{LOGO}<span class="bt"><span>PDS Creative</span><span class="tag">AI Search &amp; Growth</span></span></div><span class="ed">Care plans &amp; terms</span></div>
  <span class="eb">Step 4</span><h2>Care plans</h2><p class="sub">We watch over everything we build, fix problems fast and keep adding automations as you grow.</p>
  <table><thead><tr><th>Monthly</th>{care_head}</tr></thead><tbody>{care_body}</tbody></table>
  <p class="note">UK agencies' support plans start at £{c0['uk'][0]:,}–£{c0['uk'][1]:,} a month ({e(', '.join(n for n, _ in P.uk_links(c0)))}). 3-month minimum, then 30 days' notice.</p>
  <span class="eb">How it works</span><h2>From first call to AI that pays for itself</h2><p class="sub">The same clear steps for every client.</p>
  <div class="how">
    <div><i>01</i><b>Free AI check</b>A 30-minute call and three quick fixes to get found more often, whether you work with us or not.</div>
    <div><i>02</i><b>Audit &amp; roadmap</b>A written plan with fixed prices and the hours each step should save.</div>
    <div><i>03</i><b>Build &amp; test</b>Built, tested on your real work with you, and handed over with a video guide.</div>
    <div><i>04</i><b>Care &amp; grow</b>Monitoring, fast fixes, hours-saved reports and the next automation.</div>
  </div>
  <div class="two">
    <div><h3>The small print, in plain English</h3><ul class="sm">{terms}</ul></div>
    <div><h3>Sources for typical UK prices</h3><ul class="src">{sources}</ul></div>
  </div>
  <div class="end"><div><b>Book your free AI Opportunity Check</b><p>Pedro de Sousa · {P.EMAIL} · UK based, Hertfordshire</p></div><span class="cta">{P.SITE}/book-a-call</span></div>
  {foot(3)}
</section>
</body></html>"""

(HERE / "pricelist.html").write_text(DOC)
print("wrote pricelist.html")
