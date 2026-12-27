from anvil import *

from ._anvil_designer import TurnTemplate
from ... import cs


class Turn(TurnTemplate):
    """One question of the hostile director and the reply; after the last one also the verdict and a ready reply.
    item = Hostile.state_of(...)["turns"][i] + {own}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        t, n = self.item, self.dom_nodes
        cs.set_text(n["q"], t["question"])
        cs.set_text(n["a"], t["reply"])
        done = "held" in t
        self.verdict.visible = done
        if not done:
            return
        n["ic"].classList.add("ic-check" if t["held"] else "ic-x")
        n["row"].classList.add("yes" if t["held"] else "no")
        cs.set_text(n["word"], ("You answered it. The rule saw “%s”." % t["words"]) if t["held"] and t.get("words") else "You answered it." if t["held"] else "The question is still open.")
        cs.set_text(n["why"], ("Why it was asked again: " if t.get("press") else "Why it was asked: ") + t["why"])
        cs.set_text(n["mh"], "What a full answer needs:" if t.get("own") else "One strong reply:")
        cs.set_text(n["model"], t["model"])
