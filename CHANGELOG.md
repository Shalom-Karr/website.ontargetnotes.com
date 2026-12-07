# Changelog

## 2026-12-07

- Replaced the old copy of the On Target ABA company website with the ABA Parent Guide: a home page and six guides (what ABA is, autism evaluations, the first weeks of ABA, center-based vs in-home, insurance basics, questions to ask a provider).
- Removed the old admin dashboard, Pages Functions (`website/functions`, including all `/api` endpoints), blog, GitHub workflows and build scripts.
- `website/build.sh` is now a no-op; pages are rendered locally with `tools/build_pages.py`.
