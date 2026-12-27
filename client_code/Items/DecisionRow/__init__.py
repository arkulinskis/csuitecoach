from anvil import *

from ._anvil_designer import DecisionRowTemplate
from ... import cs


class DecisionRow(DecisionRowTemplate):
    """A decision to defend in the list of #hostile. item = Hostile.brief + {locked, mine}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        d, n = self.item, self.dom_nodes
        mine = d.get("mine") or {}
        n["a"].setAttribute("href", "#hostile/" + d["id"])
        n["ph"].style.backgroundImage = "url(%s)" % cs.photo(d["photo"])
        cs.set_text(n["t"], d["title"])
        cs.set_text(n["d"], "Against %s. %s" % (d["director"]["name"], d["director"]["line"]))
        cs.set_text(n["m"], "%s at %s, an invented company. About %d minutes." % (d["role"], d["company"], d["minutes"]))
        if d["locked"] == "account":
            word = "Free account" if d["free"] else "Needs an account"
        elif d["locked"] == "lifetime":
            word = "Lifetime access"
        elif mine.get("open"):
            word = "Carry on"
        elif mine.get("times"):
            word = "Best: %d of 3 held. Again?" % (mine.get("best") or 0)
        else:
            word = "Defend it"
        cs.set_text(n["go"], word)
