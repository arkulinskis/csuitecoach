from anvil import *

from ._anvil_designer import BoardPointTemplate
from ... import cs, state


class BoardPoint(BoardPointTemplate):
    """One of the six points of a boardroom round, before anything is said about it. item = {id, text, on}; ticking writes item['on']."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.box.text = self.item["text"]

    @handle("box", "change")
    def box_change(self, **event_args):
        self.item["on"] = bool(self.box.checked)
