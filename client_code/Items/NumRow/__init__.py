from anvil import *

from ._anvil_designer import NumRowTemplate
from ... import cs


class NumRow(NumRowTemplate):
    """One line of an income statement as a button. item = {key, label, values, sum, below, first_below, on, mark, locked, periods}.
    mark = "" | "key" (the worry shows here). Tells the statement with x-line."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        b = n["b"]
        b.className = " ".join(["nu-row"] + [c for c, on in (("sum", i.get("sum")), ("below", i.get("below")), ("gap", i.get("first_below")), ("on", i.get("on")), ("key", i.get("mark") == "key")) if on])
        b.setAttribute("aria-pressed", "true" if i.get("on") else "false")
        b.setAttribute("data-key", "line-" + i["key"])
        b.disabled = bool(i.get("locked"))
        words = ", ".join("%s: %s" % (p, v) for p, v in zip(i["periods"], i["values"]))
        b.setAttribute("aria-label", "%s. %s%s%s" % (i["label"], words, ". You marked this line" if i.get("on") else "", ". The worry shows here" if i.get("mark") == "key" else ""))
        cs.set_text(self.dom_nodes["l"], i["label"])
        for node, value in zip((n["v0"], n["v1"], n["v2"]), i["values"]):
            cs.set_text(node, value)

    def pick_click(self, event):
        self.parent.raise_event("x-line", key=self.item["key"])
