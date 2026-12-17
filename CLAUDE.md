# Working on this repo

This is Pedro's live website for PDS Creative (AI automation for UK businesses), currently served at pdscreative.com. Cloudflare Pages deploys every push to `main` within a couple of minutes.

- Static site with no build step. Edit the HTML files directly. `index.html` and `pricing.html` share `site.css`.
- Prices live in `tools/pricing/prices.py` (the source of truth: Pedro's own prices, with published typical UK prices and their sources for comparison). Never edit prices by hand in `pricing.html` or `PDS-Pricing-and-Packages.pdf`: change `prices.py`, then run `build_page.py` (it writes the whole of `pricing.html`) and `build_pdf.py` + `render.js` (see `tools/pricing/README.md`). The homepage shows no prices.
- Before pushing, check that the JavaScript parses and that pages don't scroll sideways at phone width (390px).
- Forms post to Formspree via `FORM_ENDPOINT` in `index.html` and `pricing.html`.
- `client-login.html` must keep its `noindex` meta tag.
- Brand name: PDS Creative (it will be renamed later). Services: AI audit & roadmap, workflow automation, AI agents & chatbots, care plans. No website or media services. Owner: Pedro de Sousa. Contact: pedro.de.sousa@hotmail.co.uk.
