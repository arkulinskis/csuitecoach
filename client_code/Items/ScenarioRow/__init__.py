from anvil import *

from ._anvil_designer import ScenarioRowTemplate
from ... import cs, state


class ScenarioRow(ScenarioRowTemplate):
    """A boardroom scenario in the list. item = Boardroom.brief + {n, locked, mine}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        s, n = self.item, self.dom_nodes
        mine = s.get("mine") or {}
        n["a"].setAttribute("href", "#boardroom/" + s["id"])
        n["ph"].style.backgroundImage = "url(%s)" % cs.photo(s["photo"])
        cs.set_text(n["t"], s["title"])
        cs.set_text(n["you"], s["you"])
        cs.set_text(n["m"], "%s at %s, an invented company. Five rounds, about %d minutes." % (s["role"], s["company"], s["minutes"]))
        if s["locked"] == "account":
            word = "Free with an account"
        elif s["locked"] == "lifetime":
            word = "Lifetime access"
        elif mine.get("status") == "open":
            word = "Continue round %d" % mine["round"]
        elif mine.get("status") == "done":
            word = "%d of 6 voted for you. Play it again" % (mine.get("votes") or 0)
        else:
            word = "Take your seat"
        cs.set_text(n["go"], word)
