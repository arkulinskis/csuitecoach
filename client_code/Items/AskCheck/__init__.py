from anvil import *

from ._anvil_designer import AskCheckTemplate


class AskCheck(AskCheckTemplate):
    """One honest question with a tick. item = {n, text, on}. Tells the page with x-tick(n, on)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.box.text, self.box.checked = self.item["text"], bool(self.item["on"])

    @handle("box", "change")
    def box_change(self, **event_args):
        self.parent.raise_event("x-tick", n=self.item["n"], on=bool(self.box.checked))
