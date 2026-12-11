# Platform legal documents: source

Markdown source and build script for the ten platform documents at vyant.ai/legal:

| Source (`src/`) | Page written | Document |
| --- | --- | --- |
| `platform-agreement.md` | `platform-agreement.html` | Vyant Platform Agreement: General Terms |
| `embedded-capital.md` | `embedded-capital.html` | Embedded Capital Service Terms (Exhibit A) |
| `embedded-capital-us.md` | `embedded-capital-us.html` | Exhibit A-US |
| `embedded-capital-uk.md` | `embedded-capital-uk.html` | Exhibit A-UK |
| `dpa.md` | `dpa.html` | Data Processing Addendum |
| `subprocessors.md` | `subprocessors.html` | Sub-processors (DPA Annex 3) |
| `security.md` | `security.html` | Responsible Disclosure Policy |
| `compliance-guidelines.md` | `compliance-guidelines.html` | Platform Compliance Guidelines |
| `merchant-notices.md` | `merchant-notices.html` | Merchant Notice Templates |
| `support.md` | `support.html` | Platform Support Policy |

The Terms of Use, Privacy Policy and Cookie Policy are not here. They live in `legal-src/*.md` and are built by `legal-policies.py`.

## Build

Needs Python 3.9 or later and the `markdown` package:

```
pip install markdown
cd legal-src/platform
python3 build.py              # writes ./site/
python3 build.py --out DIR    # or writes DIR/
```

The build writes 12 files: the ten document pages above, plus `index.html` (a standalone hub page) and `legal.css` (a copy of `legal.css` here). `site/` is ignored by git.

## Publishing to vyant.ai/legal

Copy **only the ten document pages** into `legal/`, then run the site's brand step:

```
cd legal-src/platform && python3 build.py && cd ../..
for f in platform-agreement embedded-capital embedded-capital-us embedded-capital-uk dpa subprocessors security compliance-guidelines merchant-notices support; do
  cp legal-src/platform/site/$f.html legal/$f.html
done
python3 legal-brand.py
```

Do not copy `index.html` or `legal.css` into `legal/`:

- `legal/index.html` is a generated redirect to the Terms of Use. The live site has no hub page.
- `legal/legal.css` is maintained by the site and differs from the copy here. The copy here exists only so that `site/` previews on its own.

`legal-brand.py` adds what these pages don't carry: the vyant.ai header and footer, the side menu order, the hub redirect, and removal of the section chips and sub-bar. After the brand step, the pages match the live ones except for line breaks around the header and footer scripts.

## Writing conventions

- Section headings are `## ` lines. Numbered clauses start a paragraph with their number (`1.1`, `A.6.7`, `US.4.3`) and get a hanging number.
- `[text]` with no link renders as a highlighted placeholder. Use it only for facts not yet confirmed. Live placeholders today: the Support Policy's phone numbers, status page, maintenance notice and effective date.
- `{Field}` renders as a template field. It is used in Merchant Notices only.
- Addresses ending `@vyant.ai` become mailto links.
- The version (1.0) and effective date (December 15, 2026) are set at the top of `build.py`. `EFFECTIVE_BY_DOC` overrides the date per document; the Support Policy still uses a placeholder.

## Owner-approved text to keep

- DPA 3.3 ends with "model improvement, meaning training Vyant's matching and eligibility models on aggregated or de-identified data as Section 8.3 of the General Terms describes" (approved December 9, 2026).
- General Terms 8.3 (derived data) and 9.2 (third-party outages), and the Support Policy hours and response commitment (December 9, 2026).
