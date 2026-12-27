from anvil import *

from ._anvil_designer import ChoiceBarTemplate
from ... import cs


class ChoiceBar(ChoiceBarTemplate):
    """One of the three courses of action after a weekly case. item = {n, text, mine, count (None = too few people), all}. Tells the page with x-choose."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        n["b"].classList.toggle("on", bool(i["mine"]))
        n["b"].setAttribute("aria-pressed", "true" if i["mine"] else "false")
        n["b"].setAttribute("data-key", "choice-%d" % i["n"])
        cs.set_text(n["t"], i["text"])
        pct = int(round(100.0 * i["count"] / i["all"])) if i.get("count") is not None and i.get("all") else None
        cs.set_text(n["n"], ("%d of %d" % (i["count"], i["all"])) if pct is not None else "Yours" if i["mine"] else "")
        n["f"].style.width = "%d%%" % (pct or 0)

    def pick_click(self, event):
        self.parent.raise_event("x-choose", n=self.item["n"])
