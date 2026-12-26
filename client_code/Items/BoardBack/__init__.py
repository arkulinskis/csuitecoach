from anvil import *

from ._anvil_designer import BoardBackTemplate
from ... import cs, state


class BoardBack(BoardBackTemplate):
    """Something from an earlier round that came back. item = {text, good}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["p"].className = "br-back" + ("" if self.item.get("good") else " bad")
        cs.set_text(self.dom_nodes["t"], self.item["text"])
