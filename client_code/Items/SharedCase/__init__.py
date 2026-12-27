from anvil import *

from ._anvil_designer import SharedCaseTemplate
from ... import cs

HEADS = [("situation", "What is going on"), ("decision", "What has to be decided"), ("by", "By when"), ("people", "Who is involved"), ("options", "The options"), ("unknown", "What isn't known yet"),
         ("answer", "What they would do")]


class SharedCase(SharedCaseTemplate):
    """A client's own case that is shared with this coach. item = OwnCases.structured."""

    def __init__(self, **properties):
        super().__init__(**properties)
        c = self.item
        cs.set_text(self.dom_nodes["t"], c["title"])
        self.parts_panel.items = [{"head": h, "text": c[k]} for k, h in HEADS if c.get(k)]
