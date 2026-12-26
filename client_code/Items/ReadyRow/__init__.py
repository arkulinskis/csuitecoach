from anvil import *

from ._anvil_designer import ReadyRowTemplate
from ... import cs, state


class ReadyRow(ReadyRowTemplate):
    """One area of the readiness profile. item = Readiness.profile item."""

    def __init__(self, **properties):
        super().__init__(**properties)
        r, n = self.item, self.dom_nodes
        step = ["none", "recall", "applied", "confirmed"].index(r["level"])
        for i in range(3):
            setattr(n["marks"].querySelector("i:nth-child(%d)" % (i + 1)), "className", "on" if i < step else "")
        cs.set_text(n["t"], r["title"])
        cs.set_text(n["l"], r["level_text"])
        cs.set_text(n["f"], ". ".join(x[0].upper() + x[1:] for x in r["facts"]) + "." if r["facts"] else "Nothing practised here yet.")
        n["a"].setAttribute("href", "#module/" + r["next"]["id"])
        cs.set_text(n["a"], r["next"]["title"])
