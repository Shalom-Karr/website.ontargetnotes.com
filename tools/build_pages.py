"""Render src/pages/*.html fragments into website/*.html plus sitemap.xml, robots.txt and 404.html."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "pages"
OUT = ROOT / "website"
BASE = "https://website.ontargetnotes.com"
SITE_NAME = "ABA Parent Guide by On Target ABA"
MAIN = "https://ontargetaba.com/"
CONTACT = "https://ontargetaba.com/contact/"
PHONE_DISPLAY = "(888) 989-5011"
PHONE_TEL = "+18889895011"

ORDER = [
    "index",
    "what-is-aba-therapy",
    "autism-evaluation-guide",
    "first-weeks-of-aba-therapy",
    "center-based-vs-in-home-aba",
    "aba-insurance-basics",
    "questions-to-ask-an-aba-provider",
]

PUBLISHER = {
    "@type": "Organization",
    "name": "On Target ABA",
    "url": MAIN,
    "telephone": PHONE_TEL,
}


def load(slug):
    raw = (SRC / f"{slug}.html").read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->\s*", raw, re.S)
    meta = json.loads(m.group(1))
    meta["body"] = raw[m.end():].strip()
    meta["slug"] = slug
    meta["url"] = f"{BASE}/" if slug == "index" else f"{BASE}/{slug}"
    meta["path"] = "/" if slug == "index" else f"/{slug}"
    return meta


def jsonld(p):
    if p["slug"] == "index":
        data = [
            {
                "@context": "https://schema.org",
                "@type": "WebSite",
                "name": SITE_NAME,
                "url": p["url"],
                "publisher": PUBLISHER,
            },
            {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "name": p["title"],
                "url": p["url"],
                "description": p["description"],
                "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": p["url"]},
                "publisher": PUBLISHER,
            },
        ]
    else:
        data = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": p["h1"],
            "description": p["description"],
            "url": p["url"],
            "mainEntityOfPage": p["url"],
            "datePublished": p["date"],
            "dateModified": p["date"],
            "inLanguage": "en-US",
            "author": {"@type": "Organization", "name": "On Target ABA", "url": MAIN},
            "publisher": PUBLISHER,
            "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": f"{BASE}/"},
        }
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")


def render(p, pages):
    e = html.escape
    crumbs = ""
    nxt = ""
    if p["slug"] != "index":
        crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Guide home</a></nav>\n'
        i = ORDER.index(p["slug"])
        if i + 1 < len(ORDER):
            n = pages[ORDER[i + 1]]
            nxt = f'<p class="next">Next: <a href="{n["path"]}">{e(n["h1"])}</a></p>\n'
        else:
            nxt = '<p class="next"><a href="/">Back to all guide topics</a></p>\n'
    lede = f'<p class="lede">{p["lede"]}</p>\n' if p.get("lede") else ""
    dated = f'<p class="meta">Updated {e(p["date_label"])}</p>\n' if p["slug"] != "index" else ""
    topics = "\n".join(
        f'          <li><a href="{pages[s]["path"]}">{e(pages[s]["h1"])}</a></li>' for s in ORDER[1:]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["description"])}">
<link rel="canonical" href="{p["url"]}">
<meta property="og:type" content="{"website" if p["slug"] == "index" else "article"}">
<meta property="og:site_name" content="{e(SITE_NAME)}">
<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["description"])}">
<meta property="og:url" content="{p["url"]}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary">
<meta name="theme-color" content="#08424C">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/assets/favicon-2026.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">
{jsonld(p)}
</script>
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header class="site-header">
  <div class="wrap wrap-wide">
    <a class="brand" href="/"><img src="/assets/favicon-2026.svg" alt="" width="32" height="32"><span>ABA Parent Guide<small>by On Target ABA</small></span></a>
    <a class="header-link" href="{MAIN}">Visit ontargetaba.com</a>
  </div>
</header>
<main id="content">
  <article class="wrap">
{crumbs}<h1>{e(p["h1"])}</h1>
{dated}{lede}{p["body"]}
<p class="note">This guide is general education for parents and caregivers. It is not medical, legal or insurance advice. Talk with your child's doctor and your insurance plan about your own situation.</p>
{nxt}  </article>
</main>
<footer class="site-footer">
  <div class="wrap wrap-wide">
    <div class="foot-grid">
      <div>
        <h2>About this guide</h2>
        <p>The ABA Parent Guide is written and run by <a href="{MAIN}">On Target ABA</a>, a provider of ABA therapy and autism testing for children in Ohio and Utah. For appointments or questions, use the <a href="{CONTACT}">On Target ABA contact page</a> or call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
      </div>
      <nav aria-label="Guide topics">
        <h2>Guide topics</h2>
        <ul class="foot-links">
{topics}
        </ul>
      </nav>
    </div>
    <p class="fine">Educational content only, not medical advice. &copy; On Target ABA.</p>
  </div>
</footer>
</body>
</html>
"""


def write(path, text):
    path.write_bytes(text.encode("utf-8"))


def main():
    pages = {s: load(s) for s in ORDER}
    for s, p in pages.items():
        write(OUT / f"{s}.html", render(p, pages))
    urls = "\n".join(
        f"  <url><loc>{p['url']}</loc><lastmod>{p['date']}</lastmod></url>" for p in pages.values()
    )
    write(OUT / "sitemap.xml",
          f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    nf = {
        "slug": "404", "url": f"{BASE}/404", "path": "/404", "title": f"Page not found | {SITE_NAME}",
        "description": "This page does not exist. Browse the ABA Parent Guide topics instead.",
        "h1": "Page not found", "lede": "", "date": pages["index"]["date"], "date_label": "",
        "body": '<p>That page is not part of this guide. Pick a topic below, or go to the <a href="/">guide home</a>.</p>',
    }
    out = render({**nf, "slug": "index"}, pages)
    out = out.replace(f'<link rel="canonical" href="{BASE}/404">\n', "")
    out = out.replace('<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"')
    out = re.sub(r'<script type="application/ld\+json">.*?</script>\n', "", out, flags=re.S)
    write(OUT / "404.html", out)
    print(f"rendered {len(pages)} pages + 404, sitemap, robots")


if __name__ == "__main__":
    main()
