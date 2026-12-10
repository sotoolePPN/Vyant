# Vyant website

Static single-page site for Vyant. Edit `index.html` only.

Each section has a clean address (vyant.ai/platforms/, /products/, /capital/, /resources/, /about/, /policies/).

`legal/` is separate: the platform partner legal hub (Platform Agreement, Embedded Capital terms, DPA and so on), built from its own Markdown sources with `build.py` in the legal-site package. Do not overwrite it with `make-pages.sh`; to update it, rebuild the hub and copy its `site/` files into `legal/`. Then run `python3 legal-brand.py`, which puts the vyant.ai header, footer, Inter font and favicon on every legal page (brand styles are in `legal/site.css`). It is safe to run more than once, and re-running it after a site header or footer change keeps the legal pages in step.
After changing `index.html`, run `./make-pages.sh` to copy it into those folders and `404.html`, then commit everything.

## Publish with GitHub Pages

1. Repository Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
2. Custom domain: `vyant.ai` (already set in the `CNAME` file).
3. At your DNS provider, point the apex domain at GitHub Pages with A records
   185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153,
   and add a CNAME record for `www` pointing to `<owner>.github.io`.
4. Once DNS resolves, tick "Enforce HTTPS".

## Before launch

- Connect the demo request form to a CRM or form backend (it currently shows a notice and sends nothing).
- Replace the illustrative API snippet under Resources with the published reference.

## Site policies (Terms of Use, Privacy, Cookies, Disclosures, Licenses)

These live in the legal hub too, built by `legal-policies.py` (run automatically by `legal-brand.py`):
`legal/terms.html` comes from `legal-src/terms-of-use.md`; Privacy, Cookies and Licenses are "coming soon" pages
whose text is in the script. It also writes `privacy/index.html` (vyant.ai/privacy), `licenses/index.html`
(vyant.ai/licenses) and `policies/index.html`, which redirects the old vyant.ai/policies address to vyant.ai/legal.

## Cookie banner and Google Tag Manager

Every page has the Google tag for Tag Manager container GTM-N87Z4Q84 immediately after `<head>`, preceded by Consent Mode
defaults (all "denied"). Google Analytics 4 (G-7SNMK1NPYP) loads only after consent, via `window.vyantLoadGA` in that head block. `consent.html` holds the cookie banner and the "Cookie Settings" control: "Accept all" switches
`analytics_storage` to "granted" (never when the browser sends Global Privacy Control) and pushes a `vyant_consent_update`
event; "Reject non-essential" sets it back to "denied" and removes `_ga` cookies. `sync-consent.py` (run by `make-pages.sh`
and `legal-brand.py`) writes both blocks into every page.
