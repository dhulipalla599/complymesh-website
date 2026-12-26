# ComplyMesh website

Dedicated site for ComplyMesh outreach credibility, redesigned Dec 26, 2026:
dark mesh hero with a crafted product visual (blocked sensitive prompt +
malicious-link warning), a "why security awareness now" section with
without/with scenario cards, recent cyber-attack statistics with sourced charts (APWG, Verizon DBIR,
IBM), country-specific validation packs (US HIPAA, EU AI Act, India
financial), a local-only interactive demo (malicious-link checker plus a
synthetic prompt scan with selectable validation packs, risk score, and
audit preview), features and
the five agents, how-it-works with an architecture strip, the no-fee 90-day
research pilot, founder, and an honest FAQ.

Truthful pre-pilot positioning throughout: no customers claimed, no invented
metrics, would-block and heuristic-detection limits stated plainly, and the
forced link override described as explicit and audit-logged.

## Tech

No-build static GitHub Pages site from `main` branch root:

- `index.html` — semantic, accessible markup (skip link, landmarks, FAQ via
  native `<details>`)
- `assets/styles.css` — design system, responsive layout, reduced-motion
  support, system font stack
- `assets/app.js` — mobile nav, scroll reveal, and the demo assessors.
  Everything runs locally in the browser; the demo never opens a link and
  makes no network calls. The link assessor is also `require()`-able in Node
  for testing.
- `assets/logo-mark.png` / `logo-lockup.png` — supplied ComplyMesh logo;
  favicon, Apple touch icon, and Open Graph image are derived from it.
  The site palette follows the logo: deep navy, teal, and green.

No trackers, no external fonts, CDNs, or images. Outbound links are the
founder's LinkedIn profile and the cited APWG / Verizon / IBM sources.

## Preview locally

```bash
python3 -m http.server 8765
# open http://localhost:8765/
```

Live via GitHub Pages: https://dhulipalla599.github.io/complymesh-website/
