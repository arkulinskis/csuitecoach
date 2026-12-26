"""The Casebook in plain HTML, for people arriving from a search and for crawlers that don't run JavaScript (2026-12-26).

/casebook lists every case; /case/<id> is one case with its story, lesson and sources, and a link into the app (#cases/<id>).
Both use the app's own words from content_cases.py, so there is one text to correct. The addresses join /sitemap.xml
through seo_routes.SEO["sitemap_extra"] (seo_routes.py itself is generated and not edited here).
"""
import html
import json
from typing import Any

import anvil
import anvil.server

from . import seo_routes
from .content_cases import CASES as _CASES

CASES: list = list(_CASES)
SEO: dict = seo_routes.SEO

TONE = {"exemplary": "Handled well", "cautionary": "A warning", "mixed": "Mixed lessons"}
CSS = """
:root{color-scheme:light dark;--bg:#F6F0E6;--surface:#FFFCF7;--ink:#261B1B;--muted:#6A5B50;--line:#D9CDBD;--brand:#7A2431;--on:#FFFCF7}
@media (prefers-color-scheme:dark){:root{--bg:#17110F;--surface:#211815;--ink:#F1E7D6;--muted:#BCAD9C;--line:#43352D;--brand:#D4B482;--on:#17110F}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.75 Jost,"Segoe UI",system-ui,sans-serif}
header,main,footer{max-width:820px;margin:auto;padding:0 24px}header{padding-top:28px;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
a{color:var(--brand)}header a{color:var(--ink);text-decoration:none;padding:6px 0}h1,h2,h3{font-family:Fraunces,Georgia,serif;font-weight:400;line-height:1.12;text-wrap:balance}
h1{font-size:clamp(2.1rem,6vw,3.6rem);margin:64px 0 16px;font-weight:300}h2{font-size:1.6rem;margin:44px 0 12px}.muted{color:var(--muted)}
.go{display:inline-block;background:var(--brand);color:var(--on);text-decoration:none;padding:14px 24px;margin:28px 0}
.lesson{border-block:1px solid var(--ink);padding:26px 0;margin:36px 0;font:300 1.35rem/1.5 Fraunces,Georgia,serif}
ul.list{list-style:none;padding:0;margin:40px 0}.list li{border-top:1px solid var(--line);padding:22px 0}.list h2{margin:0 0 6px}.list p{margin:0}
footer{padding-block:48px;color:var(--muted);font-size:.9rem}a:focus-visible{outline:2px solid var(--brand);outline-offset:3px}
"""


def _page(o, path, title, desc, body, ld):
    e = html.escape
    return ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            "<title>%s</title><meta name=\"description\" content=\"%s\"><link rel=\"canonical\" href=\"%s%s\">"
            "<meta property=\"og:title\" content=\"%s\"><meta property=\"og:description\" content=\"%s\"><meta property=\"og:type\" content=\"article\">"
            "<meta property=\"og:image\" content=\"%s/_/theme/og-image.png\"><link rel=\"icon\" href=\"/_/theme/icon.svg\"><style>%s</style>"
            "<script type=\"application/ld+json\">%s</script></head><body>"
            "<header><a href=\"/\"><b>C-Suite Coach</b></a><nav><a href=\"/casebook\">The Casebook</a> &nbsp; <a href=\"/#boardroom\">The Boardroom</a></nav></header>"
            "<main>%s</main><footer>Case studies are drawn from public reporting; the summaries are the C-Suite Coach Institute's own words. "
            "The Institute is a private, unaccredited executive-education program. No affiliation with the companies named.</footer></body></html>"
            % (e(title), e(desc), e(o), e(path), e(title), e(desc), e(o), CSS, json.dumps(ld).replace("<", "\\u003c"), body))


def list_html(o):
    e = html.escape
    items = "".join("<li><h2><a href=\"/case/%s\">%s</a></h2><p class=\"muted\">%s, %s. For the %s. %s.</p><p>%s</p></li>"
                    % (e(c["id"]), e(c["title"]), e(c["company"]), e(str(c["year"])), e(c["role"]), TONE.get(c["tone"], "Mixed lessons"), e(c["summary"]))
                    for c in CASES)
    body = ("<h1>The Casebook: %d real business decisions</h1><p class=\"muted\">What happened, what it teaches, and where to read more. Free to read.</p>"
            "<ul class=\"list\">%s</ul>" % (len(CASES), items))
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "The Casebook", "numberOfItems": len(CASES),
          "itemListElement": [{"@type": "ListItem", "position": i, "url": "%s/case/%s" % (o, c["id"]), "name": c["title"]} for i, c in enumerate(CASES, 1)]}
    return _page(o, "/casebook", "The Casebook: %d real business case studies for executives" % len(CASES),
                 "%d short, sourced business case studies for executives: what leaders decided, what followed and the lesson." % len(CASES), body, ld)


def case_html(o, c):
    e, i = html.escape, CASES.index(c)
    nxt = CASES[(i + 1) % len(CASES)]
    desc = c["summary"] if len(c["summary"]) <= 158 else c["summary"][:155].rsplit(" ", 1)[0] + "..."
    body = ("<h1>%s</h1><p class=\"muted\">%s, %s. A case for the %s. %s.</p><p>%s</p><h2>What happened</h2>%s<div class=\"lesson\">%s</div>"
            "<h2>Sources</h2><ul>%s</ul><a class=\"go\" href=\"/#cases/%s\">Open it in the app</a><p>Next case: <a href=\"/case/%s\">%s</a></p>"
            % (e(c["title"]), e(c["company"]), e(str(c["year"])), e(c["role"]), TONE.get(c["tone"], "Mixed lessons"), e(c["summary"]),
               "".join("<p>%s</p>" % e(p) for p in c["story"]), e(c["lesson"]),
               "".join("<li><a href=\"%s\" rel=\"noopener\">%s</a></li>" % (e(s[1]), e(s[0])) for s in c["sources"]),
               e(c["id"]), e(nxt["id"]), e(nxt["title"])))
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": c["title"], "description": desc, "about": c["company"],
          "url": "%s/case/%s" % (o, c["id"]), "isAccessibleForFree": True, "citation": [s[1] for s in c["sources"]],
          "publisher": {"@type": "Organization", "name": "C-Suite Coach Institute", "url": o}}
    return _page(o, "/case/" + c["id"], "%s (%s): what happened and the lesson" % (c["title"], c["company"]), desc, body, ld)


def _reply(text):
    return anvil.server.HttpResponse(200, anvil.BlobMedia("text/html; charset=utf-8", text.encode("utf-8")), headers={"Cache-Control": "public, max-age=3600"})


_extra = list(SEO.get("sitemap_extra") or [])
SEO["sitemap_extra"] = _extra + [p for p in ["/casebook"] + ["/case/" + c["id"] for c in CASES] if p not in _extra]

ROUTE: Any = getattr(anvil.server, "route", None)
if ROUTE:  # the Python 3.10+ server runtimes have it (as in seo_routes.py)
    @ROUTE("/casebook")
    def casebook_page(**params):
        return _reply(list_html(seo_routes.origin()))

    def _case_route(i, c):
        def case_page(**params):
            return _reply(case_html(seo_routes.origin(), c))
        case_page.__name__ = "case_page_%d" % i
        return ROUTE("/case/" + c["id"])(case_page)

    for _i, _c in enumerate(CASES):
        _case_route(_i, _c)
