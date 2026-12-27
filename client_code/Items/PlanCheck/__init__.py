import anvil.js
from anvil import *

from ._anvil_designer import PlanCheckTemplate
from ... import cs, state


class PlanCheck(PlanCheckTemplate):
    """A meeting, number or decision of the first 90 days. item = Transition.lists item + {mine, ask}. Saves its own tick and note (transition_item)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        cs.set_text(n["t"], i["text"])
        cs.set_text(n["w"], "By week %d. %s" % (i["week"], i["why"]))
        n["tick"].checked, n["tick"].hidden = i["done"], not i["mine"]
        n["box"].classList.toggle("done", bool(i["done"]))
        cs.set_text(n["pn"], i["note"])
        self.note_part.visible = i["mine"]
        self.note_box.text, self.note_box.placeholder = i["note"], i["ask"]
        state.set_control_attr(self.note_box, "aria-label", "%s: %s" % (i["ask"], i["text"]))
        state.set_control_attr(self.note_box, "maxlength", "600")
        n["tick"].addEventListener("change", anvil.js.report_exceptions(self._tick))

    def _tick(self, event):
        on = bool(self.dom_nodes["tick"].checked)
        if state.call("transition_item", self.item["id"], on, None):
            self.item["done"] = on
            self.dom_nodes["box"].classList.toggle("done", on)
            self.parent.raise_event("x-count")
        else:
            self.dom_nodes["tick"].checked = not on

    @handle("note_box", "lost_focus")
    def note_box_lost_focus(self, **event_args):
        text = self.note_box.text or ""
        if text != self.item["note"] and state.call("transition_item", self.item["id"], None, text):
            self.item["note"] = text
            cs.set_text(self.dom_nodes["pn"], text)

    @handle("note_box", "pressed_enter")
    def note_box_pressed_enter(self, **event_args):
        self.note_box_lost_focus()
