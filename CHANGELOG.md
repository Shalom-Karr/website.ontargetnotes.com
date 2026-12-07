# Changelog

## 2026-12-07 (SEO upgrade)

- Six new guides: early signs of autism by age, talking to your pediatrician, after an autism diagnosis, how many hours of ABA, ABA goal examples, ABA strategies at home. Each ends with an FAQ section and FAQPage JSON-LD.
- Home page lists all 12 guides by topic. Every guide has a visible breadcrumb, a Related guides block and new in-text links between guides.
- JSON-LD is one `@graph` per page: Organization (logo, sameAs ontargetaba.com), WebSite, Article with image and dateModified, BreadcrumbList.
- One branded 1200x630 OG image per page (`assets/og/`), `summary_large_image` Twitter cards, `og:image:alt`.
- Icon set: regenerated apple-touch-icon, 192/512 icons and `site.webmanifest`.
- Titles tightened to 50-60 characters; IndexNow key file added.

## 2026-12-07

- Replaced the old copy of the On Target ABA company website with the ABA Parent Guide: a home page and six guides (what ABA is, autism evaluations, the first weeks of ABA, center-based vs in-home, insurance basics, questions to ask a provider).
- Removed the old admin dashboard, Pages Functions (`website/functions`, including all `/api` endpoints), blog, GitHub workflows and build scripts.
- `website/build.sh` is now a no-op; pages are rendered locally with `tools/build_pages.py`.
