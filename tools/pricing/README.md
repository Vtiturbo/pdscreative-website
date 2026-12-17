# Pricing tools

`prices.py` is the single source of truth for every PDS Creative price, with the published typical UK price for each service (and its source) for comparison.

To change prices:
1. Edit `prices.py` (run `python3 prices.py` to check each price against the UK figures and each package against its parts).
2. `python3 build_page.py` rewrites the whole of `pricing.html`, including the quote builder.
3. `npm i @fontsource/instrument-sans @fontsource/hanken-grotesk @fontsource/jetbrains-mono` (first time only), then `python3 build_pdf.py && node render.js` rebuilds `PDS-Pricing-and-Packages.pdf`. `render.js` prints the space left above each page's footer; a negative number means a page overflows.
