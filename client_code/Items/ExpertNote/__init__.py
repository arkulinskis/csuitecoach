from anvil import *

from ._anvil_designer import ExpertNoteTemplate
from ... import cs


class ExpertNote(ExpertNoteTemplate):
    """A comment by a real, named reviewer who agreed to be shown (Experts.comments_for). There are none until the owner enters one."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x, n = self.item, self.dom_nodes
        cs.set_text(n["t"], x["text"])
        cs.set_text(n["n"], x["name"])
        cs.set_text(n["r"], x["role"])
        cs.set_text(n["d"], cs.date(x["day"], "month"))
        n["a"].setAttribute("href", x["link"])
