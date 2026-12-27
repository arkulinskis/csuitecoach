import anvil.media
from anvil import *
from anvil.js import window

from ._anvil_designer import BriefTemplate
from ... import cs, state


class Brief(BriefTemplate):
    """#brief (admins): the one-page letter to somebody the owner would like as a named reviewer (Experts.brief). It names nobody."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = state.call("admin_brief")
        if not r:
            return
        b, n = r["brief"], self.dom_nodes
        for node, key in (("title", "title"), ("intro", "intro"), ("why", "why"), ("ask_t", "ask_title"), ("get_t", "get_title"), ("pay", "pay"), ("yes", "yes")):
            cs.set_text(n[node], b[key])
        self.asks_panel.items, self.gets_panel.items = b["asks"], b["gets"]
        cs.set_text(n["cases"], "; ".join("%s (%s, %s)" % (c["title"], c["company"], c["year"]) for c in b["cases"]) + ".")
        cs.set_text(n["link"], r["link"])

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()

    @handle("docx_button", "click")
    def docx_button_click(self, **event_args):
        r = state.call("admin_brief", True)
        if r:
            anvil.media.download(r["file"])
