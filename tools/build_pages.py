"""Render src/pages/*.html fragments into website/*.html plus OG images, sitemap.xml, robots.txt, site.webmanifest and 404.html."""
import html
import json
import re
from pathlib import Path

from make_images import og_image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "pages"
OUT = ROOT / "website"
BASE = "https://website.ontargetnotes.com"
SITE_NAME = "ABA Parent Guide by On Target ABA"
SHORT_NAME = "ABA Parent Guide"
MAIN = "https://ontargetaba.com/"
CONTACT = "https://ontargetaba.com/contact/"
PHONE_DISPLAY = "(888) 989-5011"
PHONE_TEL = "+18889895011"
LOGO_URL = f"{BASE}/assets/logo.png"
ORG_ID = f"{MAIN}#organization"
SITE_ID = f"{BASE}/#website"

ORDER = [
    "index",
    "autism-signs-by-age",
    "talk-to-pediatrician-about-autism",
    "autism-evaluation-guide",
    "after-an-autism-diagnosis",
    "what-is-aba-therapy",
    "how-many-hours-of-aba-therapy",
    "aba-therapy-goals-examples",
    "questions-to-ask-an-aba-provider",
    "center-based-vs-in-home-aba",
    "aba-insurance-basics",
    "first-weeks-of-aba-therapy",
    "aba-strategies-for-parents-at-home",
]

TOPICS = [
    ("signs", "Noticing signs and getting a diagnosis"),
    ("aba", "Understanding ABA therapy"),
    ("start", "Choosing a provider and getting started"),
    ("home", "Supporting your child at home"),
]

ORG = {
    "@type": "Organization",
    "@id": ORG_ID,
    "name": "On Target ABA",
    "url": MAIN,
    "telephone": PHONE_TEL,
    "logo": {"@type": "ImageObject", "url": LOGO_URL, "width": 734, "height": 120},
    "sameAs": [MAIN],
}


def load(slug):
    raw = (SRC / f"{slug}.html").read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->\s*", raw, re.S)
    meta = json.loads(m.group(1))
    meta["body"] = raw[m.end():].strip()
    meta["slug"] = slug
    meta.setdefault("modified", meta["date"])
    meta.setdefault("related", [])
    meta["url"] = f"{BASE}/" if slug == "index" else f"{BASE}/{slug}"
    meta["path"] = "/" if slug == "index" else f"/{slug}"
    meta["image"] = f"{BASE}/assets/og/{slug}.png"
    return meta


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def faqs(body):
    m = re.search(r'<div class="faq">(.*?)</div>', body, re.S)
    if not m:
        return []
    return [(text(q), text(a)) for q, a in re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", m.group(1), re.S)]


def jsonld(p):
    site = {"@type": "WebSite", "@id": SITE_ID, "name": SITE_NAME, "url": f"{BASE}/",
            "inLanguage": "en-US", "publisher": {"@id": ORG_ID}}
    graph = [ORG, site]
    if p["slug"] == "index":
        graph.append({
            "@type": "WebPage", "@id": f"{p['url']}#webpage", "name": p["title"], "url": p["url"],
            "description": p["description"], "isPartOf": {"@id": SITE_ID}, "about": {"@id": ORG_ID},
            "primaryImageOfPage": {"@type": "ImageObject", "url": p["image"], "width": 1200, "height": 630},
            "inLanguage": "en-US",
        })
    else:
        graph.append({
            "@type": "Article", "@id": f"{p['url']}#article", "headline": p["h1"],
            "description": p["description"], "url": p["url"],
            "mainEntityOfPage": {"@type": "WebPage", "@id": p["url"]},
            "image": {"@type": "ImageObject", "url": p["image"], "width": 1200, "height": 630},
            "datePublished": p["date"], "dateModified": p["modified"], "inLanguage": "en-US",
            "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID}, "isPartOf": {"@id": SITE_ID},
        })
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": SHORT_NAME, "item": f"{BASE}/"},
                {"@type": "ListItem", "position": 2, "name": p["h1"], "item": p["url"]},
            ],
        })
        qa = faqs(p["body"])
        if qa:
            graph.append({
                "@type": "FAQPage", "@id": f"{p['url']}#faq",
                "mainEntity": [{"@type": "Question", "name": q,
                                "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa],
            })
    data = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")


def card(p):
    e = html.escape
    blurb = p.get("card") or p["description"]
    return f'<li><a href="{p["path"]}"><strong>{e(p["h1"])}</strong><span>{e(blurb)}</span></a></li>'


def topic_sections(pages):
    out = []
    for key, label in TOPICS:
        items = "\n".join(card(pages[s]) for s in ORDER[1:] if pages[s].get("topic") == key)
        out.append(f'<h2>{html.escape(label)}</h2>\n<ul class="cards">\n{items}\n</ul>')
    return "\n\n".join(out)


def render(p, pages, is404=False):
    e = html.escape
    article = p["slug"] != "index" and not is404
    crumbs = nxt = related = dated = ""
    if article:
        crumbs = (f'<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Guide home</a></li>'
                  f'<li aria-current="page">{e(p["h1"])}</li></ol></nav>\n')
        i = ORDER.index(p["slug"])
        if i + 1 < len(ORDER):
            n = pages[ORDER[i + 1]]
            nxt = f'<p class="next">Next guide: <a href="{n["path"]}">{e(n["h1"])}</a></p>\n'
        else:
            nxt = '<p class="next"><a href="/">Back to all guide topics</a></p>\n'
        if p["related"]:
            items = "\n".join(card(pages[s]) for s in p["related"])
            related = (f'<aside class="related" aria-labelledby="related-h">\n<h2 id="related-h">Related guides</h2>\n'
                       f'<ul class="cards">\n{items}\n</ul>\n</aside>\n')
        dated = f'<p class="meta">Updated <time datetime="{p["modified"]}">{e(p["date_label"])}</time></p>\n'
    body = p["body"].replace("<!--guides-->", topic_sections(pages))
    lede = f'<p class="lede">{p["lede"]}</p>\n' if p.get("lede") else ""
    topics = "\n".join(
        f'          <li><a href="{pages[s]["path"]}">{e(pages[s]["h1"])}</a></li>' for s in ORDER[1:]
    )
    og_type = "article" if article else "website"
    alt = e(f'{p["title"]}, ABA Parent Guide by On Target ABA')
    if is404:
        head_seo = '<meta name="robots" content="noindex">\n'
        ld = ""
    else:
        art = (f'<meta property="article:published_time" content="{p["date"]}">\n'
               f'<meta property="article:modified_time" content="{p["modified"]}">\n') if article else ""
        head_seo = f"""<link rel="canonical" href="{p["url"]}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{e(SITE_NAME)}">
<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["description"])}">
<meta property="og:url" content="{p["url"]}">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{p["image"]}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
{art}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(p["title"])}">
<meta name="twitter:description" content="{e(p["description"])}">
<meta name="twitter:image" content="{p["image"]}">
<meta name="twitter:image:alt" content="{alt}">
"""
        ld = f'<script type="application/ld+json">\n{jsonld(p)}\n</script>\n'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["description"])}">
{head_seo}<meta name="theme-color" content="#08424C">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/favicon-2026.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="/assets/site.css">
{ld}</head>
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
{dated}{lede}{body}
{related}<p class="note">This guide is general education for parents and caregivers. It is not medical, legal or insurance advice. Talk with your child's doctor and your insurance plan about your own situation.</p>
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


def write(path, text_):
    path.write_bytes(text_.encode("utf-8"))


def main():
    pages = {s: load(s) for s in ORDER}
    for s in pages:
        assert all(r in pages and r != s for r in pages[s]["related"]), f"bad related slug in {s}"
    for s, p in pages.items():
        write(OUT / f"{s}.html", render(p, pages))
        og_image(p["title"] if s == "index" else p["h1"], SHORT_NAME, OUT / "assets" / "og" / f"{s}.png")
    urls = "\n".join(
        f"  <url><loc>{p['url']}</loc><lastmod>{p['modified']}</lastmod></url>" for p in pages.values()
    )
    write(OUT / "sitemap.xml",
          f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    write(OUT / "site.webmanifest", json.dumps({
        "name": SITE_NAME, "short_name": SHORT_NAME, "start_url": "/", "display": "browser",
        "background_color": "#FBFAEA", "theme_color": "#08424C",
        "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"}],
    }, indent=1) + "\n")
    nf = {
        "slug": "404", "url": f"{BASE}/404", "path": "/404", "title": f"Page not found | {SITE_NAME}",
        "description": "This page does not exist. Browse the ABA Parent Guide topics instead.",
        "h1": "Page not found", "lede": "", "date": pages["index"]["date"], "modified": pages["index"]["date"],
        "date_label": "", "related": [], "image": "",
        "body": '<p>That page is not part of this guide. Pick a topic below, or go to the <a href="/">guide home</a>.</p>',
    }
    write(OUT / "404.html", render(nf, pages, is404=True))
    print(f"rendered {len(pages)} pages + 404, OG images, sitemap, robots, manifest")


if __name__ == "__main__":
    main()
