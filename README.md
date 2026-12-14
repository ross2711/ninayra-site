# ninayra-site

The Ninayra Ltd company website: a homepage and a privacy notice. Plain static HTML and CSS, no
build step. Intended for Cloudflare Pages with the build command empty and the output directory
set to the repository root.

- `index.html` — what Ninayra is, the research note, registered office, company details.
- `privacy/index.html` — the privacy notice, covering the commercial-cleaning discovery research
  (source: `ross2711/SAAS-Opp-Agent` → `reports/cleaning-self-test-privacy-notice-DRAFT.md`).

**Not live yet.** Unfinished items are marked `<!-- OUTSTANDING: ... -->` in the pages;
`python3 scripts/check.py` lists them and fails until they are filled. Fill them before the site
is published or linked from any email. Fonts (Newsreader, Instrument Sans; SIL Open Font Licence)
are served from `fonts/`, so the pages make no third-party requests. No personal data goes in this repository: no prospect,
contact or customer records.
