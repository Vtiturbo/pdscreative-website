"""Single source of truth for every PDS Creative price.

Each service has PDS Creative's own price and, where a published figure exists, the typical UK price range
for the same kind of work (with its source), shown for comparison. Run `python3 prices.py` to check them.
Prices exclude VAT. Software and AI usage are paid by the client at cost, on the client's own accounts.
"""

BRAND = "PDS Creative"
EDITION = "January 2027"
EMAIL = "hello@pdscreative.com"
SITE = "pdscreative.com"
PDF = "PDS-Pricing-and-Packages.pdf"

# Typical UK prices: (low, high, source keys). Only figures from pages we have read.
# Since 17 Dec 2026 these are the UK agencies' own published prices, checked on their sites that day,
# so the comparison is with the firms a buyer is likely to compare us with.
SRC = {
    "aap": ("AI Agency Plus", "https://aiagencyplus.com/ai-automation-cost-uk/"),
    "aap_pr": ("AI Agency Plus", "https://aiagencyplus.com/pricing/"),
    "antek": ("Antek Automation", "https://antekautomation.com/pricing"),
    "flowio": ("flowio", "https://www.flowio.co.uk/"),
    "flowmondo": ("flowmondo", "https://flowmondo.com/"),
    "hoursback": ("HoursBack", "https://www.hoursback.co.uk/"),
    "mqlflow": ("MQLFlow", "https://www.mqlflow.com/"),
    "spot": ("SpotDev", "https://www.spotdev.co.uk/blog/how-much-do-ai-agents-cost-uk"),
}

FREE_CHECK = {
    "name": "Free AI Audit",
    "desc": "A 30-minute video call, a snapshot of what ChatGPT and Google say about your business, and a one-page list of three quick wins.",
}

AUDIT = {
    "small": {"name": "AI Growth Audit", "size": "Up to 10 staff", "price": 695, "days": "Within 5 working days",
              "desc": "Whether Google and AI tools like ChatGPT recommend you, the questions customers ask most, and how you compare with competitors, including the websites that link to them. You get a written plan with costs and a 90-day order of work.",
              "uk": (750, 799, ("aap_pr", "hoursback"))},
    "team": {"name": "AI Growth Audit", "size": "11 to 50 staff", "price": 1295, "days": "Within 10 working days",
             "desc": "The same audit for larger teams, across each service line or location, with a roadmap for each.",
             "uk": (2500, 2500, ("aap_pr",)), "uk_note": "AI readiness assessment"},
}

AUTOMATION = {
    "quick": {"name": "Quick Win", "price": 795, "days": "Live in 5 working days", "workflows": 1,
              "desc": "One workflow automated end to end, e.g. enquiry to quote to calendar booking.",
              "uk": (250, 1500, ("antek", "flowmondo", "flowio", "aap_pr")), "uk_note": "starting prices for one workflow"},
    "pack": {"name": "Automation Pack", "price": 1995, "days": "Live in 2 to 3 weeks", "workflows": 3, "popular": True,
             "desc": "Three connected workflows across your email, calendar, CRM, forms and accounts.",
             "uk": (1500, 15000, ("flowio",)), "uk_note": "what most clients spend on a complete solution"},
    "dept": {"name": "Department Build", "price": 4995, "from": True, "days": "Live in 4 to 6 weeks", "workflows": 8,
             "desc": "Up to eight workflows that run a whole area such as sales, admin or customer service.",
             "uk": (5000, 20000, ("aap",))},
}

AGENTS = {
    "chatbot": {"name": "Website Chatbot", "price": 1495, "days": "Live in 1 to 2 weeks",
                "desc": "Answers customer questions 24/7 from your own information, captures leads and books calls.",
                "uk": (297, 2500, ("antek", "aap_pr")), "uk_note": "£297 setup + £57 a month (Antek); from £2,500 (AI Agency Plus)", "uk_short": "£297 + £57/mo, to £2,500"},
    "assistant": {"name": "AI Assistant", "price": 2995, "days": "Live in 2 to 3 weeks", "popular": True,
                  "desc": "An AI assistant that does one job for your team: email triage, lead qualifying, quotes or admin.",
                  "uk": (949, 8000, ("hoursback", "spot")), "uk_note": "AI agents from £949"},
    "custom": {"name": "Custom AI Agent", "price": 6995, "from": True, "days": "Live in 4 to 8 weeks",
               "desc": "A multi-step agent that works across your systems, with people approving key steps.",
               "uk": (10000, 100000, ("mqlflow",)), "uk_note": "custom builds"},
}

CARE = {
    "keep": {"name": "Keep", "price": 149, "best": "Keeps everything running",
             "uk": (150, 395, ("flowio", "aap_pr", "flowmondo"))},
    "grow": {"name": "Grow", "price": 349, "best": "Most businesses", "popular": True,
             "uk": (150, 395, ("flowio", "aap_pr", "flowmondo"))},
    "scale": {"name": "Scale", "price": 795, "best": "Busy teams adding AI fast",
              "uk": (150, 395, ("flowio", "aap_pr", "flowmondo"))},
}
CARE_ROWS = [
    ("Monitoring and error alerts", ["Yes", "Yes", "Yes"]),
    ("Fixes", ["Next working day", "Same working day", "Same working day"]),
    ("Changes and tweaks", ["1 hour a month", "3 hours a month", "8 hours a month"]),
    ("New automations", ["—", "1 small one a quarter", "1 a month"]),
    ("Review call", ["Quarterly", "Monthly", "Every 2 weeks"]),
    ("Hours-saved report", ["Quarterly", "Monthly", "Monthly"]),
]

# Packages: parts are (group, key) pairs plus months of a care plan.
PACKAGES = {
    "starter": {"name": "AI Starter", "price": 3495, "best": "Small teams starting with AI", "days": "Live in about 3 weeks",
                "parts": [("AUDIT", "small"), ("AUTOMATION", "pack"), ("AGENTS", "chatbot")], "care": None,
                "lines": ["AI Growth Audit", "Automation Pack (3 workflows)", "Website Chatbot"]},
    "growth": {"name": "AI Growth", "price": 5495, "best": "Businesses ready to save real hours", "days": "Live in about 4 weeks",
               "popular": True,
               "parts": [("AUDIT", "small"), ("AUTOMATION", "pack"), ("AGENTS", "assistant")], "care": ("grow", 3),
               "lines": ["AI Growth Audit", "Automation Pack (3 workflows)", "AI Assistant for one job", "3 months of the Grow care plan"]},
    "scale": {"name": "AI Scale", "price": 12995, "from": True, "best": "Teams of 11 to 50", "days": "Live in 6 to 8 weeks",
              "parts": [("AUDIT", "team"), ("AUTOMATION", "dept"), ("AGENTS", "custom")], "care": ("scale", 3),
              "lines": ["AI Growth Audit for teams", "Department Build (up to 8 workflows)", "Custom AI Agent", "3 months of the Scale care plan"]},
}

# Growth Autopilot: monthly AI SEO and local SEO (added 17 Dec 2026).
AUTOPILOT = {
    "core": {"name": "Growth Autopilot", "price": 295, "best": "Most small businesses",
             "lines": ["A check every two weeks of how Google, ChatGPT, Gemini and Perplexity answer the questions your customers ask",
                       "Google Business Profile optimisation: posts, photos and details kept fresh",
                       "Review requests sent and replies drafted for you",
                       "One website or local-page update a month, on the things Google and AI tools read",
                       "Website built by PDS Creative? Ask for any change in your dashboard and it's live on your site within one working day",
                       "Your own private dashboard, updated every two weeks: where you rank, what AI tools say about you, and what we did",
                       "A one-page, plain-English report each month: what changed and what's next"]},
    "plus": {"name": "Growth Autopilot Plus", "price": 495, "best": "Busy markets with strong competitors", "popular": True,
             "lines": ["Everything in Growth Autopilot",
                       "Tracking against up to 3 named competitors, side by side in your dashboard",
                       "Two new pieces of content a month: service pages, local pages or posts",
                       "A quarterly strategy call"]},
}
# Website rebuild (added 18 Dec 2026, Pedro's price). The AI Growth Audit credit (AUDIT_CREDIT) applies.
WEBSITE = {"name": "Website rebuild", "price": 1495, "from": True, "size": "Small business sites, up to about 8 pages",
           "larger": "Bigger sites are quoted after a free call.",
           "lede": "AI tools read your website's code, not its design. If the code is a mess, Google and ChatGPT can miss you. We rebuild it from the ground up so they can read every page.",
           "lines": ["A fresh design, or we keep the look you have and rebuild the code behind it",
                     "Fast on phones, with no broken links and clean code Google and AI tools can read",
                     "Structured data on every page, so AI tools know who you are, where you work and what you do",
                     "Connected to Growth Autopilot, so SEO changes go straight onto your site, in sync",
                     "Ask for changes in your client dashboard and they're done on your site within one working day",
                     "You own the code and the domain"],
           "hosting": 19,
           "hosting_note": "Hosting is included while you're on Growth Autopilot. Without it, we host and look after your site for £19 a month, or you take your code with you."}

AUTOPILOT_TERMS = [
    "Prices are per month and exclude VAT.",
    "No contract and no minimum term. Pay monthly and cancel any time before your next payment.",
    "No one can guarantee a Google ranking, and we never will. We guarantee the work, and show you the real numbers every month.",
]

# For comparison with hiring: average UK Marketing Executive base salary (Payscale, 2026).
MARKETER = {"salary": 26173, "label": "Average UK marketing executive salary",
            "source": ("Payscale, 2026", "https://www.payscale.com/research/UK/Job=Marketing_Executive/Salary")}
EMPLOYER_NI = {"rate": 0.15, "threshold": 5000,
               "source": ("GOV.UK, 2026 to 2027", "https://www.gov.uk/guidance/rates-and-thresholds-for-employers-2026-to-2027")}

AUDIT_PROMISE = ""  # Removed 18 Dec 2026: the audit is about marketing now, not hours saved. Not shown anywhere.
AUDIT_CREDIT = "Buy a build within 90 days and the £695 comes off its price."

TERMS = [
    "Prices exclude VAT where applicable.",
    "Projects: 50% to start, 50% when it goes live.",
    "Care plans: billed monthly, no contract and no minimum term. Cancel any time before your next payment.",
    "Software and AI usage (e.g. n8n, Make, Zapier, OpenAI) are paid by you at cost, on your own accounts. Most small businesses spend £30 to £500 a month; your audit gives you an estimate.",
    "You own everything we build. We keep access only while you're on a care plan.",
    "Every client signs a data-processing agreement. We never use your data to train AI models.",
]

GROUPS = {"AUDIT": AUDIT, "AUTOMATION": AUTOMATION, "AGENTS": AGENTS}


def separate_of_package(p):
    total = sum(GROUPS[g][k]["price"] for g, k in p["parts"])
    if p["care"]:
        c, months = p["care"]
        total += CARE[c]["price"] * months
    return total


def uk_range(v):
    lo, hi, _ = v["uk"]
    return f"£{lo:,}" if lo == hi else f"£{lo:,}–£{hi:,}"


def uk_links(v):
    """(name, url) for each source of an item's typical UK price."""
    return [SRC[k] for k in v["uk"][2]]


def uk_sources_used():
    keys = set()
    for _, _, v in all_items():
        keys |= set(v["uk"][2])
    for c in CARE.values():
        keys |= set(c["uk"][2])
    return sorted(keys, key=lambda k: SRC[k][0].lower())


def all_items():
    for gname, g in GROUPS.items():
        for k, v in g.items():
            yield gname, k, v


def check():
    ok = True
    for g, k, v in all_items():
        lo = v["uk"][0]
        # Not an error: where a rival starts lower, the page shows the comparison without claiming a saving.
        flag = "" if v["price"] < lo else "  (rivals start lower: no saving claimed)"
        print(f"{g:10} {v['name'] + ' ' + v.get('size', ''):34} £{v['price']:>6,}   UK {uk_range(v)}{flag}")
    for k, p in PACKAGES.items():
        sep = separate_of_package(p)
        flag = "" if p["price"] < sep else "  <-- package not cheaper than parts"
        ok &= not flag
        print(f"PACKAGE    {p['name']:34} £{p['price']:>6,}   separately £{sep:,}, saves £{sep - p['price']:,}{flag}")
    return ok


if __name__ == "__main__":
    print("all good" if check() else "check the flagged lines")
