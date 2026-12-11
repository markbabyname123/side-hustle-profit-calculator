#!/usr/bin/env python3
"""Build the three money-tools sites from source/ into dist/<site>/ (static, Cloudflare Pages).
Adds directory-style URLs (/page/), canonical, OG/Twitter tags, JSON-LD, sitemap, robots, 404,
GA4 tag, instant recalculation, mobile CSS, and short page-specific explanatory copy.
Assumptions stay labeled as illustrative. Hidden future-ad-slot stays hidden."""
import sys, json, os, re, shutil, html, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "source")
DIST = os.path.join(ROOT, "dist")
TODAY = datetime.date.today().isoformat()

SITES = {
 "business-opportunity-finder": {
  "url": "https://business-opportunity-finder.pages.dev",
  "name": "Business Opportunity Finder",
  "ga": "G-LZMMEJJWRG",
  "index": {
   "title": "Business Opportunity Finder: Local Market Gap Calculator (Free)",
   "desc": "Free business opportunity finder. Compare a local area's businesses per 10,000 residents with a benchmark to spot possible supply gaps, with a free Census county population lookup.",
   "intro": "Screen local markets for potential business supply gaps by comparing establishment density with a benchmark. Every starting number is an illustrative assumption you can edit.",
  },
  "pages": {
   "laundromat": ("Laundromat Market Opportunity Calculator (Free)", "laundromats", "a laundromat"),
   "daycare": ("Daycare Market Opportunity Calculator (Free)", "daycares and child care centers", "a daycare"),
   "dentist": ("Dental Practice Market Opportunity Calculator (Free)", "dental offices", "a dental practice"),
   "restaurant": ("Restaurant Market Opportunity Calculator (Free)", "restaurants", "a restaurant"),
   "hvac": ("HVAC Business Market Opportunity Calculator (Free)", "HVAC contractors", "an HVAC business"),
   "plumbing": ("Plumbing Business Market Opportunity Calculator (Free)", "plumbing contractors", "a plumbing business"),
   "car-wash": ("Car Wash Market Opportunity Calculator (Free)", "car washes", "a car wash"),
  },
 },
 "career-roi-calculator": {
  "url": "https://career-roi-calculator.pages.dev",
  "name": "Career ROI Calculator",
  "ga": "G-469YDPM9ZE",
  "index": {
   "title": "Career ROI Calculator: Is a New Career or Degree Worth It?",
   "desc": "Free career ROI calculator. Compare tuition, lost earnings during training, student loan payments and long-term salary to see the break-even year and net value of a career change.",
   "intro": "Compare education costs, lost earnings and long-term career income to see whether a career change or degree pays off, and in which year it breaks even. All starting figures are illustrative assumptions, not salary statistics.",
  },
  "pages": {
   "law": ("Is Law School Worth It? Law Career ROI Calculator", "law school", "a law career"),
   "nursing": ("Is Nursing School Worth It? Nursing Career ROI Calculator", "nursing school", "a nursing career"),
   "software": ("Software Engineering Career ROI Calculator (Bootcamp or Degree)", "a coding bootcamp or computer science degree", "a software engineering career"),
   "electrician": ("Electrician Career ROI Calculator: Is the Training Worth It?", "electrician training or an apprenticeship", "a career as an electrician"),
   "accounting": ("Accounting Career ROI Calculator: Degree and CPA Costs vs. Pay", "an accounting degree or CPA preparation", "an accounting career"),
   "mba": ("Is an MBA Worth It? MBA ROI Calculator", "an MBA", "a post-MBA career"),
   "trade-school": ("Is Trade School Worth It? Trade School ROI Calculator", "trade school", "a skilled trade"),
  },
 },
 "side-hustle-profit-calculator": {
  "url": "https://side-hustle-profit-calculator.pages.dev",
  "name": "Side Hustle Profit Calculator",
  "ga": "G-YEN8JQ7GYF",
  "index": {
   "title": "Side Hustle Profit Calculator: Take-Home Pay After Expenses",
   "desc": "Free side hustle profit calculator. Estimate annual revenue, pre-tax profit, monthly after-tax profit, effective hourly earnings and startup payback from your own rates, hours and costs.",
   "intro": "Estimate real take-home earnings from a side hustle after expenses, taxes and unpaid time. The starting values are hypothetical examples; replace them with your own numbers.",
  },
  "pages": {
   "delivery": ("Delivery Driver Profit Calculator: Earnings After Gas and Expenses", "delivery driving", "gas, vehicle wear, insurance and platform fees"),
   "freelance": ("Freelancing Profit Calculator: Take-Home Pay After Fees and Taxes", "freelancing", "software subscriptions, platform fees and unpaid pitching time"),
   "cleaning": ("House Cleaning Business Profit Calculator (Free)", "house cleaning", "supplies, travel between jobs and insurance"),
   "tutoring": ("Tutoring Profit Calculator: Earnings per Hour After Expenses", "tutoring", "materials, travel and unpaid prep time"),
   "pet-sitting": ("Pet Sitting Profit Calculator: Take-Home Pay After Costs", "pet sitting", "supplies, travel and platform fees"),
   "reselling": ("Reselling Profit Calculator: Flipping Profit After Fees and Shipping", "reselling and flipping items", "inventory cost, marketplace fees and shipping"),
   "handyman": ("Handyman Business Profit Calculator (Free)", "handyman work", "tools, materials, travel and insurance"),
  },
 },
}

CSS_EXTRA = """
.note{background:#fff8e6;border:1px solid #f0dca0;border-radius:10px;padding:12px 16px;margin:14px 0}
.faq dt{font-weight:700;margin-top:12px}.faq dd{margin:4px 0 0}
nav.crumbs{font-size:14px;margin:0 0 8px}
@media (max-width:640px){header,main,footer{padding:16px}header{flex-wrap:wrap;gap:6px}section{padding:16px;margin:12px 0}.fields,.results{grid-template-columns:1fr}.metric strong{font-size:22px}h1{letter-spacing:-.5px}nav a{display:block;margin:6px 0}input,select,button{font-size:16px}}
button.secondary,button[onclick]{width:auto;display:inline-block;margin-right:8px}
"""

LIVE_JS = "<script>document.getElementById('calc').addEventListener('input',function(){calc()});document.getElementById('calc').addEventListener('change',function(){calc()});</script>"

def esc(s): return html.escape(s, quote=True)

def page_meta(site, slug, raw):
    cfg = SITES[site]
    if slug == "index":
        return cfg["index"]["title"], cfg["index"]["desc"], cfg["index"]["intro"]
    if slug == "privacy":
        return f"Privacy Policy | {cfg['name']}", f"Privacy policy for {cfg['name']}: calculator inputs stay in your browser; Google Analytics is used for visit statistics.", None
    p = cfg["pages"][slug]
    if site == "business-opportunity-finder":
        title, plural, one = p
        kind = {"laundromat": "laundromat", "daycare": "daycare", "dentist": "dental practice", "restaurant": "restaurant", "hvac": "HVAC business", "plumbing": "plumbing business", "car-wash": "car wash"}[slug]
        desc = f"Free {kind} market opportunity calculator. Compare how many {plural} a local area has per 10,000 residents with a benchmark to estimate a possible gap."
        intro = f"Estimate whether a local area may be under-served by {plural} by comparing its {plural} per 10,000 residents with a benchmark. The default counts are hypothetical illustrations, not market data; replace them with Census figures for your area."
    elif site == "career-roi-calculator":
        title, training, career = p
        desc = f"Free calculator to estimate the return on {training}: tuition, income during training, loan payments and long-term earnings compared with staying in your current career."
        intro = f"Compare the cost of {training} with staying in your current job, including tuition, earnings while studying, loan payments and long-term pay in {career}. All starting figures are illustrative assumptions, not salary statistics."
    else:
        title, activity, costs = p
        desc = f"Free profit calculator for {activity}. Enter your rate, hours, expenses and taxes to estimate monthly after-tax profit, effective hourly earnings and startup payback."
        intro = f"Estimate what {activity} could actually earn after expenses, taxes and unpaid time. Remember to include {costs}. The starting values are hypothetical examples, not averages."
    return title, desc, intro

EXPLAIN = {
 "business-opportunity-finder": """<section><h2>How the market gap estimate works</h2><p>The calculator divides establishments by population to get businesses per 10,000 residents, both for the local area and for the benchmark. It then multiplies the local population by the benchmark density to estimate how many establishments the local area would have at the benchmark rate. The difference is the <em>indicative establishment gap</em>. A positive gap means the local area has fewer businesses per resident than the benchmark; a negative gap means it has more.</p><p>To find county population, enter the 2-digit state FIPS code and 3-digit county FIPS code in the Census lookup (for example, 12 and 111 for St. Lucie County, Florida). Establishment counts by industry and county are available free from the U.S. Census Bureau's <a href="https://data.census.gov/table/CBP2023.CB2300CBP">County Business Patterns</a>.</p><p class="note"><strong>Illustrative only:</strong> establishment density is a screening indicator, not proof of demand. Default counts are hypothetical until you replace them with real data.</p></section>""",
 "career-roi-calculator": """<section><h2>How the career ROI is calculated</h2><p>For each year of the comparison horizon, the calculator compares what you would earn staying in your current career with what you would earn in the new path: income during training, then the new starting salary, minus loan payments during the repayment term. It totals both paths, subtracts any tuition paid out of pocket, and finds the first year in which the new path's cumulative earnings catch up with the current career (the <em>break-even year</em>). The <em>present value of difference</em> discounts future earnings using the discount rate you enter.</p><p>Look up real wages in the <a href="https://www.bls.gov/ooh/">BLS Occupational Outlook Handbook</a> and real program costs in <a href="https://collegescorecard.ed.gov/">College Scorecard</a>.</p><p class="note"><strong>Illustrative only:</strong> starting figures are examples. The model ignores taxes, interest during school and raises that differ between careers.</p></section>""",
 "side-hustle-profit-calculator": """<section><h2>How side hustle profit is calculated</h2><p>Annual revenue is your revenue per billable hour times billable hours per week times working weeks per year. Pre-tax profit subtracts variable expenses (a percentage of revenue) and 12 months of fixed expenses. After-tax profit applies your estimated effective tax rate to any positive profit. Effective hourly earnings divide after-tax profit by all hours worked, including unpaid admin and travel time, and payback is how many months of profit it takes to recover your startup investment.</p><p class="note"><strong>Illustrative only:</strong> starting values are hypothetical examples. Taxes are simplified; actual self-employment and income taxes vary.</p></section>""",
}

FAQ = {
 "business-opportunity-finder": [("What is a good number of businesses per 10,000 residents?", "There is no universal good number. It differs by industry and area, which is why the calculator compares your local density with a benchmark you choose, such as a similar county, your state or the national rate."),
   ("Where can I find establishment counts for my county?", "The U.S. Census Bureau publishes free establishment counts by industry and county in County Business Patterns, linked on this page. The population lookup uses the Census ACS five-year estimates.")],
 "career-roi-calculator": [("What does the break-even year mean?", "It is the first year in the comparison when the cumulative earnings of the new career, after tuition and loan payments, catch up with what you would have earned staying in your current career."),
   ("Does the calculator include taxes?", "No. Results are before income taxes, and loan interest during school is not included. Treat the output as an illustrative estimate.")],
 "side-hustle-profit-calculator": [("How is effective hourly earnings different from my hourly rate?", "Effective hourly earnings subtract expenses and estimated taxes, and divide by all hours spent, including unpaid admin and travel time, so it is usually lower than the headline rate."),
   ("Are the starting values typical earnings?", "No. They are hypothetical examples to show how the calculator works. Replace them with your own rates, hours and costs.")],
}

def url_for(site, slug):
    base = SITES[site]["url"]
    return base + "/" if slug == "index" else f"{base}/{slug}/"

def jsonld(site, slug, title, desc):
    cfg = SITES[site]; u = url_for(site, slug)
    graph = []
    if slug == "index":
        graph.append({"@type": "WebSite", "@id": cfg["url"] + "/#website", "url": cfg["url"] + "/", "name": cfg["name"]})
    if slug != "privacy":
        graph.append({"@type": "WebApplication", "name": title.split(" | ")[0], "url": u, "description": desc,
                      "applicationCategory": "FinanceApplication" if site != "business-opportunity-finder" else "BusinessApplication",
                      "operatingSystem": "Any (web browser)", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                      "isPartOf": {"@id": cfg["url"] + "/#website"}})
    crumbs = [{"@type": "ListItem", "position": 1, "name": cfg["name"], "item": cfg["url"] + "/"}]
    if slug != "index":
        crumbs.append({"@type": "ListItem", "position": 2, "name": title.split(" | ")[0], "item": u})
    graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    if slug == "index":
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ[site]]})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"

def faq_html(site):
    return '<section><h2>Frequently asked questions</h2><dl class="faq">' + "".join(f"<dt>{esc(q)}</dt><dd>{esc(a)}</dd>" for q, a in FAQ[site]) + "</dl></section>"

def rewrite_links(s):
    def rep(m):
        f = m.group(1)
        return 'href="/"' if f == "index" else f'href="/{f}/"'
    return re.sub(r'href="([a-z0-9-]+)\.html"', rep, s).replace('href="style.css"', 'href="/style.css"')

def build_site(site):
    cfg = SITES[site]
    out = os.path.join(DIST, site)
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    src = os.path.join(SRC, site)
    urls = []
    for fn in sorted(os.listdir(src)):
        if not fn.endswith(".html"): continue
        slug = fn[:-5]
        s = open(os.path.join(src, fn), encoding="utf-8").read()
        title, desc, intro = page_meta(site, slug, s)
        u = url_for(site, slug)
        ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={cfg["ga"]}"></script>'
              f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","{cfg["ga"]}");</script>')
        head_extra = (f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
                      f'<link rel="canonical" href="{u}"><meta name="robots" content="index, follow">'
                      f'<meta property="og:type" content="website"><meta property="og:site_name" content="{esc(cfg["name"])}">'
                      f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{u}">'
                      f'<meta name="twitter:card" content="summary"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">'
                      f'<link rel="icon" href="/favicon.svg" type="image/svg+xml">'
                      + jsonld(site, slug, title, desc) + ga)
        if slug == "privacy":
            body = s[s.find("<h1>"):]
            s = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                 + head_extra + '<link rel="stylesheet" href="/style.css"></head><body><header><a href="/">' + esc(cfg["name"]) + '</a><span>Free • No signup</span></header><main>'
                 + body.replace("</a>", "</a></main><footer>Educational estimates, not guarantees.</footer></body></html>", 1))
            s = s.replace("No accounts or analytics are included.", "There are no user accounts.")
            s = s.replace("Update this policy before enabling advertising or analytics.",
                          "This site uses Google Analytics 4 to count visits and see which pages are used. Google Analytics uses cookies and collects information such as pages viewed, approximate location, device and browser. You can block these cookies in your browser settings or with Google's opt-out browser add-on. Advertising is not enabled.")
        else:
            s = re.sub(r"<title>.*?</title>", "", s, count=1)
            s = re.sub(r'<meta name="description" content="[^"]*">', "", s, count=1)
            s = s.replace('<link rel="stylesheet" href="style.css">', head_extra + '<link rel="stylesheet" href="/style.css">', 1)
            if intro:
                s = re.sub(r"(<h1>.*?</h1>)<p>.*?</p>", lambda m: m.group(1) + "<p>" + esc(intro) + "</p>", s, count=1)
            s = s.replace('<a href="index.html">Free money tools</a>', f'<a href="/">{esc(cfg["name"])}</a>', 1)
            if slug != "index":
                s = s.replace("<main>", '<main><nav class="crumbs" aria-label="Breadcrumb"><a href="/">' + esc(cfg["name"]) + "</a> › " + esc(re.search(r"<h1>(.*?)</h1>", s).group(1)) + "</nav>", 1)
            # extra explanatory content before related calculators
            extra = EXPLAIN[site] + (faq_html(site) if slug == "index" else "")
            s = s.replace('<section><h2>Explore related calculators</h2>', extra + '<section><h2>Explore related calculators</h2>', 1)
            s = s.replace("calc();</script></body>", "calc();</script>" + LIVE_JS + "</body>", 1)
            urls.append(u)
        if slug == "privacy": urls.append(u)
        # Source bug: exportCSV has a literal line break inside a JS string literal ('Invalid or unexpected token'),
        # which stopped the whole calculator script. Escape it.
        s = s.replace(".join('\n", ".join('\\n")
        # Census data API now redirects keyless requests to a missing_key page, so the county population lookup
        # uses Census Reporter's free, keyless API for the same ACS 5-year table (B01003).
        s = s.replace("let r=await fetch('https://api.census.gov/data/2024/acs/acs5?get=NAME,B01003_001E&for=county:'+c+'&in=state:'+s);if(!r.ok)throw Error();let a=await r.json();if(!a[1]||!Number.isFinite(Number(a[1][1])))throw Error();document.getElementById('pop').value=a[1][1];status.textContent=a[1][0]+' — ACS 2024 five-year population'", "let r=await fetch('https://api.censusreporter.org/1.0/data/show/latest?table_ids=B01003&geo_ids=05000US'+s+c);if(!r.ok)throw Error();let a=await r.json(),g='05000US'+s+c,v=a.data&&a.data[g]&&a.data[g].B01003&&a.data[g].B01003.estimate?Number(a.data[g].B01003.estimate.B01003001):NaN;if(!Number.isFinite(v))throw Error();document.getElementById('pop').value=v;status.textContent=a.geography[g].name+' — '+(a.release?a.release.name:'ACS')+' population: '+v.toLocaleString('en-US')")
        s = s.replace("Retrieve county population from the Census ACS 2024 five-year API.", "Retrieve county population from the Census ACS five-year estimates (via the free Census Reporter API).")
        s = rewrite_links(s)
        s = s.replace('<div id="future-ad-slot" hidden></div>', '<div id="future-ad-slot" hidden></div>')
        s = s.replace("<footer>Educational estimates, not guarantees.", f"<footer>© {datetime.date.today().year} {esc(cfg['name'])}. Educational estimates, not guarantees.")
        dest = out if slug == "index" else os.path.join(out, slug)
        os.makedirs(dest, exist_ok=True)
        open(os.path.join(dest, "index.html"), "w", encoding="utf-8").write(s)
    css = open(os.path.join(src, "style.css"), encoding="utf-8").read() + CSS_EXTRA
    open(os.path.join(out, "style.css"), "w").write(css)
    open(os.path.join(out, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {cfg['url']}/sitemap.xml\n")
    open(os.path.join(out, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in sorted(urls, key=lambda x: (x.count('/'), x))) + "</urlset>\n")
    open(os.path.join(out, "favicon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#075c80"/><text x="16" y="23" font-size="20" font-family="sans-serif" fill="#fff" text-anchor="middle">$</text></svg>\n')
    open(os.path.join(out, "404.html"), "w").write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | {esc(cfg["name"])}</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/style.css"></head><body><main><h1>Page not found</h1><p>That page does not exist. <a href="/">Go to the {esc(cfg["name"])}</a>.</p></main></body></html>\n')
    open(os.path.join(out, "_headers"), "w").write("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n/style.css\n  Cache-Control: public, max-age=3600\n")
    print(site, "pages:", len(urls))

if __name__ == "__main__":
    only = sys.argv[1:]
    for site in SITES:
        if only and site not in only: continue
        build_site(site)
