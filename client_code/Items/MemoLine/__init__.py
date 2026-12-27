from anvil import *

from ._anvil_designer import MemoLineTemplate
from ... import cs


class MemoLine(MemoLineTemplate):
    """An option on the printed memo. item = {name, good, bad}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        cs.set_text(n["n"], i.get("name") or "Option")
        cs.set_text(n["g"], "For: " + i["good"] if i.get("good") else "")
        cs.set_text(n["b"], "Against: " + i["bad"] if i.get("bad") else "")
