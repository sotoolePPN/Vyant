#!/usr/bin/env python3
"""Build Vyant's own site policies into the legal hub, and the short addresses that point at them.

Run by legal-brand.py after it brands the pages; safe to run more than once.

  legal/terms.html        Terms of Use, from legal-src/terms-of-use.md
  legal/privacy.html      Privacy Policy (coming soon)
  legal/cookies.html      Cookie Policy (coming soon)
  legal/disclosures.html  Disclosures
  legal/licenses.html     Licenses and registrations (coming soon)
  privacy/index.html      vyant.ai/privacy  -> the Privacy Policy, at that address
  licenses/index.html     vyant.ai/licenses -> the licenses page, at that address
  policies/index.html     vyant.ai/policies -> moved to vyant.ai/legal (redirect)

It also adds a "Terms and policies" group to the side menu of every legal page and to the legal home page.
"""
import html, pathlib, re

root = pathlib.Path(__file__).resolve().parent
legal = root / "legal"
EFFECTIVE = "December 15, 2026"

# ---- page list: file, menu label, title, meta line, crumb, card summary ----
POLICIES = [
    ("terms.html", "Terms of Use", "Terms of Use", "For businesses using Vyant to find financing",
     "How businesses use Vyant to find financing: eligibility, credit authorisation, data, arbitration and contact details."),
    ("privacy.html", "Privacy Policy", "Privacy Policy", "United States",
     "What personal information Vyant collects, how it is used and shared, and your rights, including under the FCRA, GLBA and US state privacy laws."),
    ("cookies.html", "Cookie Policy", "Cookie Policy", "United States</span><span>Last updated December 15, 2026",
     "The cookies and similar technologies Vyant uses on vyant.ai, the Vyant Dashboard and the application flow, and how to manage them."),
    ("disclosures.html", "Disclosures", "Disclosures", "Applies to vyant.ai",
     "Vyant is not a lender. How financing on vyant.ai is offered and decided."),
    ("licenses.html", "Licenses", "Licenses and Registrations", "State broker registrations and licences",
     "The states where Vyant is registered or licensed as a commercial financing broker. Coming soon."),
]

COMING = '<p class="soon-note">Coming soon. {what} will be published here.</p>'
BODIES = {
    "privacy.html": COMING.format(what="Vyant's Privacy Policy") +
        '<p>Questions about how Vyant handles personal information: <a href="mailto:legal@vyant.ai">legal@vyant.ai</a>. '
        'Platform partners: the <a href="dpa.html">Data Processing Addendum</a> governs personal data exchanged under the Platform Agreement.</p>',
    "cookies.html": COMING.format(what="Vyant's Cookie Policy") +
        '<p>Questions: <a href="mailto:legal@vyant.ai">legal@vyant.ai</a>.</p>',
    "disclosures.html":
        '<p>Vyant is not a lender. Financing is provided by partner lenders, who make their own credit decisions. '
        'All offers are subject to approval, and terms vary. Examples and figures marked illustrative are not offers of credit. '
        'All applications are subject to lender review and approval.</p>',
    "licenses.html": COMING.format(what="The list of states where Vyant is registered or licensed as a commercial financing broker") +
        '<p>Questions: <a href="mailto:legal@vyant.ai">legal@vyant.ai</a>.</p>',
}

# ---- markdown (as exported from the Word draft) to the legal page markup ----
def inline(t, ph=False):
    if ph:
        t = t.replace("\\[", "\x01").replace("\\]", "\x02")
    t = t.replace("\\[", "[").replace("\\]", "]").replace("\\$", "$").replace("\\.", ".")
    links = []
    def keep(m):
        links.append((re.sub(r"</?u>", "", m.group(1)), m.group(2)))
        return f"\x00{len(links)-1}\x00"
    t = re.sub(r"\[((?:<u>)?[^\]]+?(?:</u>)?)\]\(([^)]+)\)", keep, t)
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\b([\w.+-]+@vyant\.ai)\b(?![^<]*</a>)", r'<a href="mailto:\1">\1</a>', t)
    t = t.replace("\x01", '<mark class="ph">[').replace("\x02", "]</mark>")
    t = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])", r"<em>\1</em>", t)
    return re.sub("\x00(\\d+)\x00", lambda m: '<a href="{1}">{0}</a>'.format(html.escape(links[int(m[1])][0]), html.escape(links[int(m[1])][1])), t)

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

TABLE_HEADS = {"Identifiers": ("Category", "Examples", "Disclosed for a business purpose", "Sold or shared"),
               "Know and access": ("Right", "What it means"),
               "Account and application information": ("Information", "How long we keep it")}

def table(items):
    rows = [[re.sub(r"^\*\*(.*)\*\*$", r"\1", c.strip()) for c in re.split(r"  \n", it)] for it in items]
    rows = [[r[0]] + [re.sub(r"^[^:]{3,40}:\s*", "", c) if ":" in c and len(r) > 2 else c for c in r[1:]] for r in rows]
    head = TABLE_HEADS.get(rows[0][0], ("",) * len(rows[0]))
    th = "".join(f"<th>{h}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="scroll"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'

def terms_body():
    return md_body("terms-of-use.md")

def md_body(name, ph=False):
    src = (root / "legal-src" / name).read_text(encoding="utf-8")
    blocks = [b.strip("\n") for b in re.split(r"\n\s*\n", src) if b.strip()]
    out, ul = [], []
    for b in blocks[2:]:                      # skip title and effective-date lines
        b = b.strip()
        if b.startswith("- "):
            ul.append(b[2:]); continue
        if ul:
            out.append(table(ul) if all("  \n" in it for it in ul) else "<ul>" + "".join(f"<li>{inline(it, ph)}</li>" for it in ul) + "</ul>"); ul = []
        h = re.match(r"^(\d+)\\\.\s+(.+)$", b) or (ph and re.match(r"^\*\*(\d+)\.\s+([^*]+)\*\*$", b))
        if h:
            out.append(f'<h2 id="{slug(h[1] + " " + h[2])}">{h[1]}. {inline(h[2])}</h2>'); continue
        h3 = ph and re.match(r"^\*\*([^*]+)\*\*$", b)
        if h3:
            out.append(f"<h3>{inline(h3[1], ph)}</h3>"); continue
        c = re.match(r"^\*\*((?:\d+(?:\.\d+)*\.?|\d+\([a-z]\)))\s+(.+?)\*\*\s*(.*)$", b, re.S)
        if c:
            out.append(f'<p class="cl"><span class="num">{c[1].rstrip(".")}</span> <strong>{inline(c[2])}</strong> {inline(c[3])}</p>'); continue
        b = re.sub(r"  \n", "<br>", b)
        out.append(f"<p>{inline(b, ph).replace('&lt;br&gt;', '<br>')}</p>")
    if ul:
        out.append(table(ul) if all("  \n" in it for it in ul) else "<ul>" + "".join(f"<li>{inline(it)}</li>" for it in ul) + "</ul>")
    return "\n".join(out)

# ---- shared pieces ----
TOP = ("terms.html", "privacy.html", "cookies.html")          # "Terms and policies", first in the menu
OTHER = ("disclosures.html", "licenses.html")                 # joined to the Support group, renamed "Other"
CUR = ' aria-current="page"'

def add_menu(s, current=None):
    lab = {f: label for f, label, *_ in POLICIES}
    li = lambda f, cls="": f'<li{cls}><a href="{f}"{CUR if f == current else ""}>{lab[f]}</a></li>'
    s = re.sub(r'<p class="navg">Terms and policies</p><ul class="pol">.*?</ul>', '', s, flags=re.S)
    s = re.sub(r'<li class="pol-x">.*?</li>', '', s, flags=re.S)
    s = s.replace('<p class="navg">Support</p>', '<p class="navg">Other</p>', 1)
    top = '<p class="navg">Terms and policies</p><ul class="pol">' + "".join(li(f) for f in TOP) + "</ul>"
    s = re.sub(r'(<aside class="side"><nav[^>]*>)', lambda m: m[1] + top, s, count=1)
    extra = "".join(li(f, ' class="pol-x"') for f in OTHER)
    return re.sub(r'(<p class="navg">Other</p><ul>.*?)(</ul>)', lambda m: m[1] + extra + m[2], s, count=1, flags=re.S)

template = (legal / "security.html").read_text(encoding="utf-8")

def page(f, label, title, meta, summary):
    s = template
    s = re.sub(r"<title>.*?</title>", f"<title>{title} | Vyant</title>", s, count=1)
    s = re.sub(r'<meta name="claude:search" content="[^"]*">',
               f'<meta name="description" content="{html.escape(summary)}">', s, count=1)
    s = re.sub(r'(<aside class="side"><nav[^>]*>.*?)(</nav></aside>)',
               lambda m: re.sub(r' aria-current="page"', "", m[1]) + m[2], s, count=1, flags=re.S)
    s = add_menu(s, f)
    body = (terms_body() if f == "terms.html" else md_body("privacy-policy.md") if f == "privacy.html"
            else md_body("cookie-policy.md", ph=True) if f == "cookies.html" else BODIES[f])
    group = "Other" if f in OTHER else "Terms and policies"
    main = (f'<main class="doc"><p class="crumb"><a href="index.html">Legal</a> / {group}</p>\n'
            f"<h1>{title}</h1>\n"
            + ("" if "soon-note" in body else f'<p class="meta"><span>Effective {EFFECTIVE}</span><span>{meta}</span></p>\n') +
            f'<p class="meta"><span>{meta}</span></p>\n' * ("soon-note" in body) +
            f'<article class="body">{body}</article>\n</main>')
    s = re.sub(r'<main class="doc">.*?</main>', lambda _: main, s, count=1, flags=re.S)
    (legal / f).write_text(s, encoding="utf-8")

for p in POLICIES:
    page(*p)

# side menu on every other legal page
for f in sorted(legal.glob("*.html")):
    if f.name in [p[0] for p in POLICIES] or f.name == "index.html":
        continue
    s = f.read_text(encoding="utf-8"); n = add_menu(s)
    if n != s:
        f.write_text(n, encoding="utf-8")

# legal home: "Terms and policies" cards first; Disclosures and Licenses join Support, renamed "Other"
hub = (legal / "index.html").read_text(encoding="utf-8")
card = lambda f, cls="card": next(f'<a class="{cls}" href="{f}"><span class="ct">{label}</span><span class="cs">{html.escape(summary)}</span>'
                                  f'<span class="ca">{meta}</span></a>' for g, label, title, meta, summary in POLICIES if g == f)
hub = re.sub(r'<h2 id="terms-and-policies">.*?</div>\n?', "", hub, flags=re.S)
hub = re.sub(r'<a class="card pol-x" href="[^"]*">.*?</a>', "", hub, flags=re.S)
hub = hub.replace('<section class="wrap list">',
                  '<section class="wrap list"><h2 id="terms-and-policies">Terms and policies</h2><div class="cards">'
                  + "".join(card(f) for f in TOP) + '</div>\n', 1)
hub = hub.replace('<h2 id="support">Support</h2>', '<h2 id="other">Other</h2>', 1)
hub = re.sub(r'(<h2 id="other">Other</h2><div class="cards">.*?)(</div>)',
             lambda m: m[1] + "".join(card(f, "card pol-x") for f in OTHER) + m[2], hub, count=1, flags=re.S)
(legal / "index.html").write_text(hub, encoding="utf-8")

# short addresses: the page itself, with links resolved from /legal/
for short, f in (("privacy", "privacy.html"), ("licenses", "licenses.html")):
    s = (legal / f).read_text(encoding="utf-8").replace("<head>", '<head><base href="/legal/">', 1)
    (root / short).mkdir(exist_ok=True)
    (root / short / "index.html").write_text(s, encoding="utf-8")

# vyant.ai/policies moved to vyant.ai/legal
REDIRECT = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved to vyant.ai/legal</title>
<meta name="robots" content="noindex"><link rel="canonical" href="https://vyant.ai/legal/">
<script>var m={"#l-privacy":"/privacy/","#l-terms":"/legal/terms.html","#l-cookies":"/legal/cookies.html","#l-disclosures":"/legal/disclosures.html"};
location.replace(m[location.hash]||"/legal/terms.html");</script>
<meta http-equiv="refresh" content="0; url=/legal/terms.html"></head>
<body><p>This page has moved to <a href="/legal/terms.html">vyant.ai/legal</a>.</p></body></html>
"""
(root / "policies").mkdir(exist_ok=True)
(root / "policies" / "index.html").write_text(REDIRECT, encoding="utf-8")
print("built", len(POLICIES), "policy pages, /privacy, /licenses and the /policies redirect")

# no legal home page: vyant.ai/legal opens the Terms of Use
HUB = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Legal | Vyant</title>
<meta name="robots" content="noindex"><link rel="canonical" href="https://vyant.ai/legal/terms.html">
<script>location.replace("terms.html"+location.hash);</script>
<meta http-equiv="refresh" content="0; url=terms.html"></head>
<body><p><a href="terms.html">Vyant Terms of Use</a></p></body></html>
"""
(legal / "index.html").write_text(HUB, encoding="utf-8")
print("legal/index.html now opens the Terms of Use")
