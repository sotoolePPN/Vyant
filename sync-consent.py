#!/usr/bin/env python3
"""Copy the cookie banner block (consent.html) into every page that has a footer:
index.html, legal/*.html, privacy/, licenses/ and partners/**. Safe to run more than once.
Run by make-pages.sh and legal-brand.py; set the Google Analytics ID in consent.html only."""
import pathlib, re

root = pathlib.Path(__file__).resolve().parent
block = (root / "consent.html").read_text(encoding="utf-8").strip()
pages = [root / "index.html", *sorted((root / "legal").glob("*.html")),
         root / "privacy" / "index.html", root / "licenses" / "index.html", *sorted((root / "partners").glob("**/*.html"))]
n = 0
for p in pages:
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8")
    if "<footer" not in s:          # redirect pages
        continue
    new = re.sub(r"\s*<!-- vyant-consent:.*?<!-- /vyant-consent -->\s*", "", s, flags=re.S)
    new = re.sub(r"\s*</body>", "\n" + block.replace("\\", "\\\\") + "\n</body>", new, count=1)
    if new != s:
        p.write_text(new, encoding="utf-8"); n += 1
print(f"cookie banner synced into {n} page(s)")

# Google tag (Tag Manager container GTM-N87Z4Q84) immediately after <head> on every page, with consent "denied"
# by default; Google Analytics 4 (G-7SNMK1NPYP) loads only once a visitor has accepted analytics.
#
# by default; a visitor's stored "Accept all" (and no Global Privacy Control) grants analytics before the container loads.
HEAD = """<!-- vyant-gtm -->
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('consent', 'default', {analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', wait_for_update: 500});
  window.vyantLoadGA = function () {           /* Google Analytics 4: loaded only after consent */
    if (window.vyantGA) return; window.vyantGA = true;
    var s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=G-7SNMK1NPYP';
    document.head.appendChild(s); gtag('config', 'G-7SNMK1NPYP');
  };
  try { if (navigator.globalPrivacyControl !== true && /(?:^|; )vyant_consent=accepted/.test(document.cookie)) { gtag('consent', 'update', {analytics_storage: 'granted'}); window.vyantLoadGA(); } } catch (e) {}
</script>
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-N87Z4Q84"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>
<!-- /vyant-gtm -->"""
h = 0
for p in sorted(root.glob("**/*.html")):
    if any(part.startswith(".") for part in p.relative_to(root).parts) or p.name == "consent.html":
        continue
    s = p.read_text(encoding="utf-8")
    if "<head>" not in s:
        continue
    new = re.sub(r"\s*<!-- vyant-gtm -->.*?<!-- /vyant-gtm -->", "", s, flags=re.S)
    new = new.replace("<head>", "<head>\n" + HEAD, 1)
    if new != s:
        p.write_text(new, encoding="utf-8"); h += 1
print(f"Google tag synced into {h} page(s)")
