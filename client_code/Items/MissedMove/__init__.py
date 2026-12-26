from anvil import *

from ._anvil_designer import MissedMoveTemplate
from ... import cs, state


class MissedMove(MissedMoveTemplate):
    """Something to do better next time, with a button that makes it a Monday move. item = {text, why, good, scenario}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        m, n = self.item, self.dom_nodes
        cs.set_text(n["t"], m["text"] if m["good"] else "A trap: " + m["text"][0].lower() + m["text"][1:])
        cs.set_text(n["w"], m["why"])
        self.move_button.visible = bool(m["good"] and m.get("monday") and state.me())
        state.set_control_attr(self.move_button, "aria-label", "Do this on Monday: " + (m.get("monday") or m["text"]))

    @handle("move_button", "click")
    def move_button_click(self, **event_args):
        r = state.call("add_move", self.item["monday"], self.item["scenario"], "#boardroom/" + self.item["scenario_id"], cs.today())
        if r:
            self.move_button.text, self.move_button.enabled = "On your list", False
            state.toast("On your list. We will ask how it went in a week.", "ok")
