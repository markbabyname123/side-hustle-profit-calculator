# Side Hustle Profit Calculator

Live: https://side-hustle-profit-calculator.pages.dev (Cloudflare Pages project `side-hustle-profit-calculator`, Daniel's Cloudflare account). No custom domain yet.

- `source/`: original static pages, stylesheet and robots.txt.
- `build.py`: builds `dist/side-hustle-profit-calculator/` from `source/` (run `python build.py side-hustle-profit-calculator`). Adds directory URLs (/page/), canonical tags, meta descriptions, Open Graph/Twitter tags, JSON-LD (WebApplication, BreadcrumbList, FAQPage on the home page), sitemap.xml, robots.txt, 404 page, favicon, the GA4 tag, instant recalculation on input, mobile CSS, and short explanatory copy. It also fixes a source bug (a line break inside a JavaScript string broke the calculator script).
- `dist/side-hustle-profit-calculator/`: the deployed site.
- `.github/workflows/daily-rebuild.yml`: rebuilds `dist/side-hustle-profit-calculator/` daily (06:05 ET) and on pushes.
- Deployment: the scheduled workflow `money-tools-deploy.yml` in markbabyname123/civic-sites checks out this repo and deploys `dist/side-hustle-profit-calculator/` to Cloudflare Pages daily, because this repo holds no Cloudflare token.

All calculator assumptions are illustrative and editable. The hidden future ad slot stays off. No paid APIs.
