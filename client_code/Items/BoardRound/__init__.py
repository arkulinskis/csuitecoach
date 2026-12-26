from anvil import *

from ._anvil_designer import BoardRoundTemplate
from ... import cs, state


class BoardRound(BoardRoundTemplate):
    """A finished round, folded away: the member's own answer and the model answer. item = a past entry of Boardroom.state_of."""

    def __init__(self, **properties):
        super().__init__(**properties)
        r, n = self.item, self.dom_nodes
        cs.set_text(n["t"], "Round %d: %s" % (r["n"], r["title"]))
        cs.set_text(n["s"], "%d of %d sound points%s" % (r["good_done"], r["good_all"], ", %s" % state.plural(r["traps"], "trap") if r["traps"] else ""))
        cs.set_text(n["mine"], r["text"])
        cs.set_text(n["model"], r["model"])
