from anvil import *

from ._anvil_designer import CirclePostTemplate
from ... import cs, state


class CirclePost(CirclePostTemplate):
    """A take or a comment in a peer group. item = Circles._post. Tells the page with x-act(key "drop" / "report")."""

    def __init__(self, **properties):
        super().__init__(**properties)
        p, n = self.item, self.dom_nodes
        cs.set_text(n["n"], "You" if p["mine"] else p["name"])
        cs.set_text(n["w"], "%s, %s" % (p["industry"], state.ago(p["created"])))
        cs.set_text(n["t"], p["text"])
        if p["hidden"]:
            n["box"].classList.add("dim")
        self.drop_button.visible = p["mine"]
        self.report_button.visible = not p["mine"] and not p["reported"] and not p["hidden"]
        cs.set_text(n["r"], "You reported this. An admin will read it." if p["reported"] else "")

    @handle("drop_button", "click")
    def drop_button_click(self, **event_args):
        self.parent.raise_event("x-act", key="drop", item=self.item)

    @handle("report_button", "click")
    def report_button_click(self, **event_args):
        self.parent.raise_event("x-act", key="report", item=self.item)
