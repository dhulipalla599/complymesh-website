# ComplyMesh website

Multi-page product site (rebuilt Dec 28, 2026 from the single-page version,
which was too text-heavy): a lean homepage, a features index, one page per
feature with an animated demo video, how-it-works, a live local demo, the
research pilot, and an FAQ.

Pages: `index.html`, `features.html`, `feature-browser-extension.html`,
`feature-malicious-links.html`, `feature-ai-gateway.html`,
`feature-policy-packs.html` (country validations; `validations.html`
redirects here), `feature-audit-evidence.html`, `feature-local-first.html`,
`how-it-works.html`, `demo.html`, `pilot.html`, `faq.html`.

Each feature has an 8-second muted animated demo video in
`assets/videos/` (MP4 + poster JPG), generated programmatically with
`tools/build_videos.py` (PIL frames piped to ffmpeg). Videos autoplay muted
and loop, pause offscreen, and respect `prefers-reduced-motion` (controls
shown instead). Synthetic data only.

Truthful pre-pilot positioning throughout: no customers claimed, no invented
metrics, would-block and heuristic-detection limits stated on each feature
page, forced link override described as explicit and audit-logged. Threat
stats cite APWG, Verizon DBIR, and IBM.

## Tech

No-build static GitHub Pages site from `main` branch root. Shared header,
nav (hamburger at 1180px and below), and footer on every page.
`assets/styles.css` is the Hallmark Console theme (graphite, amber primary
action, teal instrument accents, logo palette). `assets/app.js` runs the
mobile nav, scroll reveal, video handling, and the local demo assessors;
no network calls, no trackers, no external fonts or CDNs.

## Preview locally

```bash
python3 -m http.server 8765
# open http://localhost:8765/
```

Live via GitHub Pages: https://dhulipalla599.github.io/complymesh-website/
