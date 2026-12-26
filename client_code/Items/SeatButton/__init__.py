from anvil import *

from ._anvil_designer import SeatButtonTemplate
from ... import cs, state


class SeatButton(SeatButtonTemplate):
    """A seat at the boardroom table as a button. item = {id, name, title, lean, words, on}. Tells the table with x-seat."""

    def __init__(self, **properties):
        super().__init__(**properties)
        s, n = self.item, self.dom_nodes
        lean = s.get("lean") or 0
        n["b"].className = "seat" + (" toward" if lean >= 1 else " away" if lean < 0 else "") + (" on" if s.get("on") else "")
        n["b"].setAttribute("aria-pressed", "true" if s.get("on") else "false")
        n["b"].setAttribute("data-key", "seat-" + s["id"])
        cs.set_text(n["name"], s["name"])
        cs.set_text(n["title"], s["title"])
        cs.set_text(n["words"], s["words"])

    def pick_click(self, event):
        self.parent.raise_event("x-seat", seat_id=self.item["id"])
