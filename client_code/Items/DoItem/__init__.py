from anvil import *

from ._anvil_designer import DoItemTemplate
from ... import state


class DoItem(DoItemTemplate):
    """A line in a Do / Avoid list. item = {text, good, monday}. monday = a member may put it on their Monday list (x-monday)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["ic"].className = "ic ic-check" if self.item.get("good") else "ic ic-x"
        self.dom_nodes["text"].textContent = self.item.get("text") or ""
        self.monday_button.visible = bool(self.item.get("monday"))
        if self.item.get("monday"):
            self.monday_button.tooltip = "Put this on my list for Monday"
            state.set_control_attr(self.monday_button, "aria-label", "Do this on Monday: " + (self.item.get("text") or ""))

    @handle("monday_button", "click")
    def monday_button_click(self, **event_args):
        self.parent.raise_event("x-monday", text=self.item.get("text"))
