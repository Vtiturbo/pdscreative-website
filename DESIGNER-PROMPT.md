# Prompt for the website designer agent: PDS Creative, PDS brand design

You are working on the PDS Creative website (pdscreative.com), a UK AI SEO and local SEO agency
run by Pedro de Sousa in Hertfordshire. This folder is the complete site in its approved
PDS brand design. Read `README.md` and `CLAUDE.md` first, then `site.css` and `index.html`.

## The most important rule
**The design must stay exactly as it is in these files.** These files are the approved design.
Do not restyle, reinterpret, "improve" or swap any colour, font, spacing, corner radius, layout
or animation. Use `site.css` and the page markup as they are. Anything new must reuse the
existing classes and patterns so it looks identical to the rest of the site.

## What the site is
- Static HTML pages sharing one stylesheet, `site.css`. Hosted on Cloudflare Pages from GitHub;
  `main` deploys live. Clean URLs (`/pricing` serves `pricing.html`).
- Public pages: `index.html`, `ai-growth-audit.html`, `growth-autopilot.html`,
  `what-we-can-build.html`, `pricing.html`, `faq.html`, `book-a-call.html`,
  `ai-for-accountants.html`, `ai-automation-cost-uk.html`.
- Generated pages: `ai-growth-audit.html`, `ai-for-accountants.html` and
  `ai-automation-cost-uk.html` are built by `tools/pages/build_pages.py`; `pricing.html` by
  `tools/pricing/build_page.py`. Edit the generator and rerun it. Never hand-edit the output.
- `client-login.html` is the client dashboard. It has its own inline styles in the same brand colours and font (white and cool grey, a navy sign-in panel, indigo buttons).
- `book-a-call.html` has its own inline styles in the same brand colours and font.
- The contact form posts to Formspree.

## The design system (for reference; it is already in site.css)
- **Colour, taken from the PDS logo:** white `#ffffff` and cool grey `#f3f4f9` bands. Text
  navy `#0E1015`, secondary text `#5d6479`. Brand indigo `#4356E0` for buttons, links and
  eyebrows (hover `#3446C9`). Periwinkle `#9DB1FF` for the eyebrow dot, and for accents on dark
  backgrounds. One deep navy showcase band per page (`#0E1015`, inner panels `#161B29` and
  `#1F2638`). Warm `#F2B36B` / `#b64400` only for "gap found" states.
- **Type:** Plus Jakarta Sans (Google Fonts, weights 400 to 800). Headlines are weight 800 with
  tight negative letter-spacing. Body text is 17px.
- **Eyebrows:** bold indigo text with a small periwinkle square before it.
- **Buttons:** squared-off (12px radius), bold text. Filled indigo with a soft indigo shadow for
  the main action; indigo outline for the second. Text links end in "→".
- **Navigation:** sticky white bar, 68px tall, with a large PDS logo and the "AI Search &
  Growth" tagline on the left. Links sit on the right with a grey hover pill, then a "Free AI
  check" button. Burger menu under 900px.
- **Shapes:** large rounded panels (28 to 32px radius), no borders. Generous section padding
  of 72 to 140px.
- **Homepage hero:** centred, on a soft periwinkle glow fading to cool grey, with the
  "Your path to being found" journey card as the product shot.
- **Service tiles:** two rounded, left-aligned tiles of uneven width (1.12 : 0.88). AI Growth
  Audit is on cool grey; Growth Autopilot is on navy. Each has its own drawn SVG.
- **Motion:** sections fade and rise in on scroll (the `.rv` class plus the
  IntersectionObserver script at the end of `index.html`), and the audit walkthrough animates
  its steps. Everything must stay visible with JavaScript off and with reduced motion.
- **Footer:** cool grey, small text, one row of links, copyright line.

## Homepage structure (index.html)
1. Centred hero: eyebrow, "Get found on Google and ChatGPT.", lede, two buttons, proof ticks,
   journey card.
2. Two service tiles: AI Growth Audit and Growth Autopilot.
3. "Two AI SEO services. Done properly." with what each includes.
4. Navy band: the four-step audit walkthrough (a made-up example practice, labelled as such).
5. How it works: four numbered cards.
6. Why PDS Creative: four icon cards.
7. Free AI Opportunity Check tile.
8. Contact form, then footer.

## Other rules
- Keep all existing wording, prices, search keywords, structured data, meta tags and forms
  unless told otherwise. Pricing stays off the homepage.
- No sideways scrolling at 390px wide; check phone, tablet and desktop.
- If you ever have to change `site.css`, bump `?v=` on every page that links to it and in
  both generators.
- Work on a branch; only `main` goes live.

## Your task
[Write what you want the agent to do next here, e.g. "add a case studies page in this style".]
