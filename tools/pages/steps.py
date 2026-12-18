"""The one set of 4 steps used on every page (homepage, audit, Growth Autopilot, pricing). Edit here only.
Hand-written pages (index.html, growth-autopilot.html) carry a copy between <!-- steps:start --> and <!-- steps:end -->:
run  python3 tools/pages/steps.py  after editing to update them."""
import pathlib, re

STEPS = [
    ("Your competitors", "We look at your top 5 competitors and what's working for them."),
    ("Where you stand", "Plain-English findings, one simple sentence each."),
    ("Your 90-day plan", "Clear steps, each backed by what a competitor already achieved."),
    ("A little better every month", "We check, fix, publish and report."),
]


def cards_html():
    return '<!-- steps:start --><div class="how">' + "".join(f'<div class="rv"><h3>{t}</h3><p>{d}</p></div>' for t, d in STEPS) + '</div><!-- steps:end -->'


def steps_html(extra="", heading="Four clear steps", band="band alt"):
    return (f'<section class="{band}" id="how">\n  <div class="wrap wide">\n'
            f'    <div class="head rv"><span class="eyebrow">How it works</span><h2>{heading}</h2></div>\n'
            f'    {cards_html()}{extra}\n  </div>\n</section>')


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parents[2]
    for f in ["index.html", "growth-autopilot.html"]:
        p = root / f
        s = p.read_text()
        s2 = re.sub(r"<!-- steps:start -->.*?<!-- steps:end -->", lambda m: cards_html(), s, count=1, flags=re.S)
        p.write_text(s2)
        print(("updated " if s2 != s else "unchanged ") + f)
