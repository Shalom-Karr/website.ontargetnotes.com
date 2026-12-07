# ABA Parent Guide by On Target ABA

Static resource site served at https://website.ontargetnotes.com (Cloudflare Pages project `ontargetaba-com`, root dir `website`, build command `bash build.sh`).

Plain-language guides for parents on ABA therapy and autism evaluations. Each page links to the matching page on https://ontargetaba.com.

## Layout

- `src/pages/*.html`: page bodies. Each starts with a JSON comment holding `title`, `description`, `h1`, `lede`, `date`, `date_label`.
- `tools/build_pages.py`: renders `src/pages` into `website/*.html` with the shared header, footer, canonical, Open Graph and JSON-LD, and writes `website/sitemap.xml`, `website/robots.txt` and `website/404.html`.
- `website/`: the deployed output, committed. `website/build.sh` does nothing; Cloudflare serves the files as they are.

## Editing

1. Edit or add a file in `src/pages/` (a new page also needs its slug in `ORDER` in `tools/build_pages.py`).
2. Run `python tools/build_pages.py`.
3. Commit both the source and the regenerated `website/` files.

## Content rules

- Text is written for this site. Do not copy text from ontargetaba.com.
- Company facts (locations, services, phone) only as stated on the main site. No prices, waitlist promises, outcome claims or medical advice.
- Every outbound ontargetaba.com link must return 200.
- Canonicals are `https://website.ontargetnotes.com/<slug>` with no trailing slash (Cloudflare Pages serves `/slug` and redirects `/slug.html`).
