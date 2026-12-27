from anvil import *

from ._anvil_designer import PartTemplate
from ... import cs


class Part(PartTemplate):
    """A heading and its text (the parts of a case). item = {head, text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        cs.set_text(self.dom_nodes["h"], self.item["head"])
        cs.set_text(self.dom_nodes["p"], self.item["text"])
