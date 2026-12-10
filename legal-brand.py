#!/usr/bin/env python3
"""Apply vyant.ai branding (fonts, header, footer, favicon) to the pages in legal/.

The legal hub is generated elsewhere from Markdown (build.py in the legal-site package).
If it is rebuilt and copied into legal/ again, run this script afterwards:

    python3 legal-brand.py

It is safe to run more than once. It only touches legal/*.html; the shared styles live in
legal/site.css (site tokens, header, footer) and legal/legal.css (document layout).
"""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent
legal = root / "legal"
site = (root / "index.html").read_text(encoding="utf-8")

FONT = ('<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800'
        '&display=swap" rel="stylesheet">')
ICONS = ('<link rel="icon" href="/favicon.ico" sizes="48x48">'
         '<link rel="icon" href="/favicon.svg" type="image/svg+xml">'
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">'
         '<link rel="manifest" href="/site.webmanifest">')

def site_header():
    h = re.search(r'<header class="site">.*?</header>', site, re.S).group(0)
    h = h.replace('href="#" data-sec="contact"', 'href="/#contact"')
    h = re.sub(r'\s*data-go="[^"]*"', '', h)
    return h

def site_footer():
    f = re.search(r'<footer>.*?</footer>', site, re.S).group(0)
    # section links become /page/#section so they work from outside the single-page site
    f = re.sub(r'href="([^"#]*)" data-sec="([^"]+)"', r'href="\1#\2"', f)
    f = f.replace('<a href="/legal/">Legal</a>', '<a href="/legal/" aria-current="page">Legal</a>')
    return f.replace('<footer>', '<footer class="sitefoot">', 1)

SUBNAV = ('<div class="legalbar"><div class="wrap legalbar-in">'
          '<a class="legalhome" href="/legal/">Platform legal</a>'
          '<nav class="topnav" aria-label="Legal">{links}</nav></div></div>')

SCRIPT = ('<script>(function(){var n=document.getElementById("nav"),b=document.getElementById("burger");'
          'if(n&&b)b.addEventListener("click",function(){var o=n.classList.toggle("open");'
          'b.setAttribute("aria-expanded",o)});'
          # outside vyant.ai (the claude.ai preview) the site is one page with #views beside legal/: rewrite /path/ links to it
          'if(/(^|\\.)vyant\\.ai$|^localhost$|^127\\.0\\.0\\.1$/.test(location.hostname))return;'
          'document.querySelectorAll("a[href^=\\"/\\"]").forEach(function(a){var h=a.getAttribute("href"),'
          'l=/^\\/legal\\/([a-z-]+\\.html)$/.exec(h),m=/^\\/([a-z-]*)\\/?(#.*)?$/.exec(h);'
          'if(l){a.setAttribute("href",l[1]);return}if(!m)return;'
          'if(m[1]==="legal"){a.setAttribute("href","index.html");return}'
          'if(m[1]==="privacy"||m[1]==="licenses"){a.setAttribute("href",m[1]+".html");return}'
          'a.setAttribute("href","../index.html"+(m[1]?"#"+m[1]:""))})})();</script>')

HUB_INTRO = (
    '<p>The terms, policies and disclosures that apply when you use Vyant, whether you are a business looking for financing '
    'or a platform offering Vyant to your customers.</p>\n'
    '<p class="order"><strong>Businesses:</strong> the <a href="terms.html">Terms of Use</a> and '
    '<a href="privacy.html">Privacy Policy</a> cover your use of Vyant and the information you share.</p>\n'
    '<p class="order"><strong>Platform partners:</strong> one agreement, accepted when you sign up. Each service and market '
    'you switch on adds a standard exhibit, with nothing to negotiate or sign. If documents conflict, the most specific wins: '
    'a signed Order Form, then the DPA for personal data, then the Market Exhibit, the Service Terms and the General Terms.</p>\n')

header, footer = site_header(), site_footer()
changed = 0
for page in sorted(legal.glob("*.html")):
    s = page.read_text(encoding="utf-8")
    before = s
    # fonts and favicon
    s = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?family=[^"]+" rel="stylesheet">', FONT, s)
    if 'href="/favicon.svg"' not in s:
        s = s.replace('<link rel="preconnect" href="https://fonts.googleapis.com">', ICONS + '<link rel="preconnect" href="https://fonts.googleapis.com">', 1)
    if 'href="site.css"' not in s:
        s = s.replace('<link rel="stylesheet" href="legal.css">', '<link rel="stylesheet" href="site.css"><link rel="stylesheet" href="legal.css">')
    # header: the site header, then the legal document bar
    m = re.search(r'<header class="top">.*?</header>', s, re.S)
    if m:
        nav = re.search(r'<nav class="topnav">(.*?)</nav>', m.group(0), re.S)
        links = nav.group(1) if nav else ''
        s = s[:m.start()] + header + s[m.end():]
    else:  # already branded: refresh the site header from index.html
        s = re.sub(r'<header class="site">.*?</header>', lambda _: header, s, count=1, flags=re.S)
    # footer: keep the legal contacts strip, add the site footer under it
    s = s.replace('<footer class="foot">', '<div class="foot">', 1)
    s = re.sub(r'(<div class="foot"><div class="wrap footin">.*?</div>)</footer>', r'\1</div>', s, count=1, flags=re.S)
    s = re.sub(r'<footer class="sitefoot">.*?</footer>', '', s, flags=re.S)
    s = re.sub(r'(<div class="foot"><div class="wrap footin">.*?</div></div>)', lambda m: m.group(1) + footer, s, count=1, flags=re.S)
    # hub: no stacked-documents graphic; its precedence note moves into the intro
    fig = re.search(r'<figure class="stackfig".*?</figure>', s, re.S)
    if fig:
        cap = re.search(r'<figcaption>(.*?)</figcaption>', fig.group(0), re.S)
        s = s[:fig.start()] + s[fig.end():]
        if cap:
            s = s.replace('<p class="small">Questions about these terms:',
                          '<p class="order">' + cap.group(1).strip() + '</p>\n<p class="small">Questions about these terms:', 1)
    s = re.sub(r'<script>\(function\(\)\{var n=document\.getElementById\("nav"\).*?</script>\n?', '', s, flags=re.S)
    # no "On this page" chip row on the document pages
    s = re.sub(r'<nav class="toc[^"]*" aria-label="On this page">.*?</nav>\n?', '', s, flags=re.S)
    # no legal sub-bar under the site header (the breadcrumb, sidebar and footer link cover it)
    s = re.sub(r'<div class="legalbar">.*?</nav></div></div>', '', s, count=1, flags=re.S)
    # hub intro: general, for businesses, platforms and site visitors alike
    s = re.sub(r'(<div class="lead"><h1>[^<]*</h1>).*?(<p class="small">Questions about these terms:)',
               lambda m: m.group(1) + HUB_INTRO + m.group(2).replace("Questions about these terms:", "Questions about any of these documents:"),
               s, count=1, flags=re.S)
    s = s.replace('<h2 id="agreement">Agreement</h2>', '<h2 id="agreement">Platform agreement</h2>', 1)
    s = s.replace('<p class="navg">Agreement</p>', '<p class="navg">Platform agreement</p>', 1)
    # hub headline
    s = s.replace('<div class="lead"><h1>Legal terms for Vyant platform partners</h1>', '<div class="lead"><h1>Legal</h1>', 1)
    if 'id="burger"' in s:
        anchor = '<!-- vyant-consent:' if '<!-- vyant-consent:' in s else '</body>'
        s = s.replace(anchor, SCRIPT + '\n' + anchor, 1)
    if s != before:
        page.write_text(s, encoding="utf-8"); changed += 1
print(f"branded {changed} legal page(s)")

# then the site policy pages, /privacy, /licenses and the /policies redirect
import runpy
runpy.run_path(str(root / "legal-policies.py"))

# and the cookie banner on every page
runpy.run_path(str(root / "sync-consent.py"))
