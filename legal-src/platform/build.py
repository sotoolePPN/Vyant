"""Build the Vyant platform legal documents (static HTML) from Markdown sources.

Usage:
    python3 build.py              # writes ./site/
    python3 build.py --out DIR    # writes DIR/

Writes one page per document in src/ plus index.html (a standalone hub) and
legal.css. See README.md for which of these the website uses.
"""
import argparse
import html
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "site"
VERSION, EFFECTIVE = "1.0", "December 15, 2026"
EFFECTIVE_BY_DOC = {"support": "[Publication Date]"}

DOCS = [
    # slug, title, nav label, group, applies, summary
    ("platform-agreement", "Vyant Platform Agreement: General Terms", "Platform Agreement", "Agreement",
     "Accepted when you create a Vyant account", "The master agreement: structure, fees, confidentiality, liability, changes and disputes."),
    ("embedded-capital", "Embedded Capital Service Terms", "Embedded Capital Service Terms", "Agreement",
     "Accepted when you turn on Embedded Capital", "How referrals, Platform Commission, true-ups, inactive accounts and the 24-month tail work. Exhibit A to the Platform Agreement."),
    ("embedded-capital-us", "Exhibit A-US: Embedded Capital, United States", "Exhibit A-US: United States", "Agreement",
     "Accepted when you enable the US market", "Eligible business users, available states, Vyant's broker registrations and US conduct rules."),
    ("embedded-capital-uk", "Exhibit A-UK: Embedded Capital, United Kingdom", "Exhibit A-UK: United Kingdom", "Agreement",
     "Accepted when you enable the UK market", "Companies and LLPs only, the UK lender panel, conduct rules and London-seated arbitration."),
    ("dpa", "Data Processing Addendum", "Data Processing Addendum", "Data and security",
     "Accepted with the Platform Agreement", "Controller and processor roles, transfers, security, breach notice and retention."),
    ("subprocessors", "Sub-processors", "Sub-processors", "Data and security",
     "Annex 3 to the DPA", "The third parties that process data for Vyant, by purpose, market and location."),
    ("security", "Responsible Disclosure Policy", "Responsible Disclosure", "Data and security",
     "Public policy for security researchers", "How to report a vulnerability, what we commit to, and safe harbour."),
    ("compliance-guidelines", "Platform Compliance Guidelines: Embedded Capital", "Compliance Guidelines", "Platform rules",
     "Part of the Embedded Capital Service Terms", "Shared responsibility model, in-product rules, marketing approval, complaints and records."),
    ("merchant-notices", "Business User Notice Templates", "Business User Notices", "Platform rules",
     "Part of the Embedded Capital Service Terms", "The exact wording Platforms show business users: referral, introducer, consent and footer."),
    ("support", "Platform Support Policy", "Support Policy", "Support",
     "Policy, not part of the Agreement", "Telephone and email support on weekdays, 9 am to 6 pm UK time and 9 am to 6 pm Eastern Time, with a one-business-day response commitment."),
]
CUR = ' aria-current="page"'
GROUPS = ["Agreement", "Data and security", "Platform rules", "Support"]

FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">'

STACK_SCRIPT = """<script>{const lab=()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}};lab();}</script>"""


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def render_md(text):
    body = markdown.markdown(text, extensions=["tables"])
    heads = []

    def add_id(m):
        inner = m.group(1)
        plain = re.sub(r"<[^>]+>", "", inner)
        hid = slugify(plain)
        heads.append((hid, plain))
        return f'<h2 id="{hid}">{inner}</h2>'

    body = re.sub(r"<h2>(.*?)</h2>", add_id, body)
    # tables: scroll wrapper + stacked layout on phones
    body = body.replace("<table>", '<div class="scroll"><table class="stack">').replace("</table>", "</table></div>")
    # clause numbers such as 1.1, A.6.7, US.4.3 get a hanging number
    body = re.sub(r"<p>((?:[A-Z]{1,2}\.)?\d+(?:\.\d+)+) ", r'<p class="cl"><span class="num">\1</span> ', body)
    # unresolved placeholders [like this] (but not markdown links, already converted)
    body = re.sub(r"\[([^\[\]<>]{1,80})\]", r'<mark class="ph" title="To be confirmed before publication">\1</mark>', body)
    # template fields {Platform}
    body = re.sub(r"\{([^{}<>]{1,40})\}", r'<span class="field">\1</span>', body)
    # email addresses as text + mailto link
    body = re.sub(r"(?<![\w@/:\"])([a-z]+@vyant\.ai)", r'<a href="mailto:\1">\1</a>', body)
    return body, heads


def header(active):
    return f"""<header class="top"><div class="wrap topin">
<a class="brand" href="index.html" aria-label="Vyant legal home"><span class="mark" aria-hidden="true"></span>Vyant<span class="sub">Legal</span></a>
<nav class="topnav"><a href="index.html"{' aria-current="page"' if active == 'index' else ''}>All documents</a><a href="subprocessors.html"{' aria-current="page"' if active == 'subprocessors' else ''}>Sub-processors</a><a href="support.html"{' aria-current="page"' if active == 'support' else ''}>Support</a><a href="security.html"{' aria-current="page"' if active == 'security' else ''}>Security</a></nav>
</div></header>
"""


FOOTER = """<footer class="foot"><div class="wrap footin">
<div><strong>Vyant Financial, Inc.</strong><br>12 East 49th Street, New York, NY 10017</div>
<div class="contacts"><span>Legal notices <a href="mailto:legal@vyant.ai">legal@vyant.ai</a></span><span>Complaints <a href="mailto:complaints@vyant.ai">complaints@vyant.ai</a></span><span>Support <a href="mailto:support@vyant.ai">support@vyant.ai</a></span><span>Security <a href="mailto:security@vyant.ai">security@vyant.ai</a></span></div>
</div></footer>"""


def page(title, search, active, main):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="{html.escape(search)}">
{FONT}<link rel="stylesheet" href="legal.css"></head>
<body>{header(active)}{main}{FOOTER}{STACK_SCRIPT}</body></html>"""


def sidenav(active):
    out = []
    for g in GROUPS:
        items = "".join(
            f'<li><a href="{s}.html"{CUR if s == active else ""}>{html.escape(n)}</a></li>'
            for s, _, n, grp, _, _ in DOCS if grp == g)
        out.append(f'<p class="navg">{g}</p><ul>{items}</ul>')
    return f'<aside class="side"><nav aria-label="Legal documents">{"".join(out)}</nav></aside>'


def eff_html(slug):
    e = EFFECTIVE_BY_DOC.get(slug, EFFECTIVE)
    return f'<mark class="ph">{e[1:-1]}</mark>' if e.startswith("[") else e


def pager(slug):
    i = [d[0] for d in DOCS].index(slug)
    prev = DOCS[i - 1] if i > 0 else None
    nxt = DOCS[i + 1] if i + 1 < len(DOCS) else None
    a = f'<a class="pg prev" href="{prev[0]}.html"><span>Previous</span>{html.escape(prev[2])}</a>' if prev else '<span></span>'
    b = f'<a class="pg next" href="{nxt[0]}.html"><span>Next</span>{html.escape(nxt[2])}</a>' if nxt else '<a class="pg next" href="index.html"><span>Back to</span>All documents</a>'
    return f'<nav class="pager" aria-label="More documents">{a}{b}</nav>'


def build_doc(slug, title, nav, group, applies, summary):
    body, heads = render_md((SRC / f"{slug}.md").read_text())
    toc = "".join(f'<a href="#{h}">{html.escape(t)}</a>' for h, t in heads)
    main = f"""<div class="wrap docgrid">{sidenav(slug)}
<main class="doc"><p class="crumb"><a href="index.html">Legal</a> / {html.escape(group)}</p>
<h1>{html.escape(title)}</h1>
<p class="meta"><span>Version {VERSION}</span><span>Effective {eff_html(slug)}</span><span>{html.escape(applies)}</span></p>
<nav class="toc scroll" aria-label="On this page">{toc}</nav>
<article class="body">{body}</article>
{pager(slug)}
<p class="prior">Earlier versions of this document are kept in your Dashboard (General Terms 13.4). Version {VERSION} is the first published version.</p>
</main></div>"""
    search = f"{title} for Vyant platform partners. {summary} Part of Vyant's public legal terms hub, laid out as a readable contract page with numbered clauses and a section index."
    (OUT / f"{slug}.html").write_text(page(f"{nav} | Vyant", search, slug, main))


def build_index():
    rows = []
    for g in GROUPS:
        rows.append(f'<h2 id="{slugify(g)}">{g}</h2><div class="cards">')
        for s, t, n, grp, applies, summary in DOCS:
            if grp != g:
                continue
            rows.append(f'<a class="card" href="{s}.html"><span class="ct">{html.escape(n)}</span><span class="cs">{html.escape(summary)}</span><span class="ca">{html.escape(applies)} · v{VERSION}</span></a>')
        rows.append("</div>")
    main = f"""<main>
<section class="hero"><div class="wrap heroin">
<div class="lead"><h1>Legal terms for Vyant platform partners</h1>
<p>One agreement, accepted when you sign up. Each service and each market you switch on adds a standard exhibit, with nothing to negotiate or sign.</p>
<p class="small">Questions about these terms: <a href="mailto:legal@vyant.ai">legal@vyant.ai</a></p></div>
<figure class="stackfig" aria-label="How the documents fit together">
<div class="layer l3"><span class="when">When you enable a market</span><span class="what">Market Exhibit</span><span class="tabs"><a href="embedded-capital-us.html">US</a><a href="embedded-capital-uk.html">UK</a><span class="soon">CA soon</span></span><span class="note">plus your Commission Schedule</span></div>
<div class="layer l2"><span class="when">When you turn on Embedded Capital</span><a class="what" href="embedded-capital.html">Embedded Capital Service Terms</a><span class="note">with the Compliance Guidelines and Business User Notices</span></div>
<div class="layer l1"><span class="when">When you create your account</span><a class="what" href="platform-agreement.html">Platform Agreement: General Terms</a><span class="note">with the Data Processing Addendum</span></div>
<figcaption>If documents conflict, the most specific wins: a signed Order Form, then the DPA for personal data, then the Market Exhibit, the Service Terms and the General Terms.</figcaption>
</figure></div></section>
<section class="wrap list">{''.join(rows)}
</section></main>"""
    search = "Vyant's public legal hub for platform partners offering Embedded Capital. Lists the click-through Platform Agreement, the Embedded Capital Service Terms, US and UK market exhibits, data processing addendum, sub-processors, compliance guidelines, business user notices and responsible disclosure policy, with a layered diagram of how they fit together."
    (OUT / "index.html").write_text(page("Vyant Legal", search, "index", main))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT, help="output folder (default: ./site)")
    OUT = ap.parse_args().out.resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "legal.css", OUT / "legal.css")
    for d in DOCS:
        build_doc(*d)
    build_index()
    print("built", len(DOCS) + 1, "pages")
