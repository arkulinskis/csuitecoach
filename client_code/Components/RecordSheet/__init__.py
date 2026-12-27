from anvil import *

from ._anvil_designer import RecordSheetTemplate
from ... import cs, state


class RecordSheet(RecordSheetTemplate):
    """The skill record as it looks (Record.build). draw(record). No score, no rank: titles, counts, whose mark it is."""

    def draw(self, r):
        n = self.dom_nodes
        cs.set_text(n["name"], r["name"])
        cs.set_text(n["since"], "On C-Suite Coach since " + cs.date(r["since"], "month") if r["since"] else "")
        self.certs_part.visible = bool(r["certs"] or r["programs"])
        self.certs_panel.items = [{"title": c["title"], "sub": "Certificate %s, %s" % (c["code"], cs.date(c["issued"], "long")), "href": "#certificate/" + c["code"]} for c in r["certs"]]
        self.programs_panel.items = [{"title": p["title"], "sub": "%d of %d modules done" % (p["done"], p["all"])} for p in r["programs"]]
        self.cases_part.visible = bool(r["case_count"] or r["boards"] or r["defended"] or r["numbers"])
        cs.set_text(n["cases_head"], state.plural(r["case_count"], "case written", "cases written"))
        more = [state.plural(r["boards"], "board vote") if r["boards"] else "", state.plural(r["defended"], "decision defended", "decisions defended") if r["defended"] else "",
                state.plural(r["numbers"], "statement read", "statements read") if r["numbers"] else ""]
        cs.set_text(n["cases_line"], ("Also: " + ", ".join(m for m in more if m) + ". " if any(more) else "") + "The marks are their own: they ticked which points their answer covered.")
        self.cases_panel.items = [{"title": c["title"], "sub": state.plural(c["tries"], "attempt"), "state": "Own mark %d%%" % c["own"]} for c in r["cases"]]
        self.notes_part.visible = bool(r["notes"] or r["others"])
        cs.set_text(n["notes_line"], "%s marked by somebody who didn't want their name or comment shown." % state.plural(r["others"], "more answer", "more answers") if r["others"] else "Each of them agreed that their name and comment may be shown here.")
        self.notes_panel.items = [{"title": x["by"], "sub": "%s, %s" % (x["case"], cs.date(x["day"])), "note": x["text"], "state": "Gave %d%%" % x["mark"]} for x in r["notes"]]
        self.nothing.visible = not (self.certs_part.visible or self.cases_part.visible or self.notes_part.visible)
