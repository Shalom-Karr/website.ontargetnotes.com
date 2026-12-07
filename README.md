# ABA Parent Guide by On Target ABA

Static resource site served at https://website.ontargetnotes.com (Cloudflare Pages project `ontargetaba-com`, root dir `website`, build command `bash build.sh`).

Plain-language guides for parents on ABA therapy and autism evaluations. Each page links to the matching page on https://ontargetaba.com.

## Layout

- `src/pages/*.html`: page bodies. Each starts with a JSON comment holding `title` (50-60 chars, query first), `description` (140-160 chars), `h1`, `lede`, `date`, `date_label`, and for guides `topic` (`signs`, `aba`, `start` or `home`), `card` (one-line summary for guide cards) and `related` (3 sibling slugs). Optional `modified` (ISO date) feeds `dateModified` and the sitemap `lastmod`; it defaults to `date`.
- FAQ sections: end a guide with `<h2>Common questions</h2><div class="faq"><h3>Q</h3><p>A</p>...</div>`. The build turns the pairs into FAQPage JSON-LD.
- The home page body holds `<!--guides-->`, which the build replaces with the guide cards grouped by topic.
- `tools/build_pages.py`: renders `src/pages` into `website/*.html` with the shared header, visible breadcrumb, related-guides block, footer, canonical, Open Graph/Twitter tags and one JSON-LD `@graph` (Organization, WebSite, plus Article + BreadcrumbList + FAQPage on guides). It also writes one 1200x630 OG image per page to `website/assets/og/<slug>.png`, and `website/sitemap.xml`, `website/robots.txt`, `website/site.webmanifest` and `website/404.html`. Needs Pillow and a Segoe UI or DejaVu Sans font.
- `tools/make_images.py`: OG image renderer; run it directly to regenerate the icon PNGs (`apple-touch-icon.png`, `icon-192.png`, `icon-512.png`).
- `website/`: the deployed output, committed. `website/build.sh` does nothing; Cloudflare serves the files as they are.

## Editing

1. Edit or add a file in `src/pages/` (a new page also needs its slug in `ORDER` in `tools/build_pages.py`).
2. Run `python tools/build_pages.py </dev/null`.
3. Commit both the source and the regenerated `website/` files.

## Content rules

- Text is written for this site. Do not copy text from ontargetaba.com.
- Company facts (locations, services, phone) only as stated on the main site. No prices, waitlist promises, outcome claims or medical advice.
- Every outbound ontargetaba.com link must return 200.
- Canonicals are `https://website.ontargetnotes.com/<slug>` with no trailing slash (Cloudflare Pages serves `/slug` and redirects `/slug.html`).

## IndexNow

Key: `d356e8a89b98d75fa80787043d4ce3d9`, served at `https://website.ontargetnotes.com/d356e8a89b98d75fa80787043d4ce3d9.txt` (file `website/d356e8a89b98d75fa80787043d4ce3d9.txt`, contents = the key). After a deploy, ping with:

```bash
curl -s -X POST https://api.indexnow.org/indexnow -H 'Content-Type: application/json; charset=utf-8' -d '{"host":"website.ontargetnotes.com","key":"d356e8a89b98d75fa80787043d4ce3d9","keyLocation":"https://website.ontargetnotes.com/d356e8a89b98d75fa80787043d4ce3d9.txt","urlList":["https://website.ontargetnotes.com/", "https://website.ontargetnotes.com/autism-signs-by-age"]}'
```
