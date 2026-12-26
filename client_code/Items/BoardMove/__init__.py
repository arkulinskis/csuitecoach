from anvil import *

from ._anvil_designer import BoardMoveTemplate
from ... import cs, state


class BoardMove(BoardMoveTemplate):
    """One of the six points after the round: whether it helped, whether the member's answer had it, and why. item = {text, good, did, why, who}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        m, n = self.item, self.dom_nodes
        good, did = m["good"], m["did"]
        n["row"].className = "br-move " + ("yes" if good == did else "no")
        if good:
            n["ic"].className = "ic ic-check" if did else "ic ic-alert"
            word = "You had this" if did else "You left this out"
        else:
            n["ic"].className = "ic ic-x" if did else "ic ic-check"
            word = "This cost you" if did else "A trap you avoided"
        cs.set_text(n["word"], word)
        cs.set_text(n["text"], m["text"])
        cs.set_text(n["why"], m["why"] + ((" " + m["who"]) if did and m.get("who") else ""))
