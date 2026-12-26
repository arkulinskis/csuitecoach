from anvil import *

from ._anvil_designer import MoveRowTemplate
from ... import cs, state


class MoveRow(MoveRowTemplate):
    """A Monday move on Home: waiting for its day, or asking how it went. item = Moves._view. Tells the page with x-moves."""

    def __init__(self, **properties):
        super().__init__(**properties)
        m, n = self.item, self.dom_nodes
        cs.set_text(n["t"], m["text"])
        n["from"].hidden = not m.get("label")
        cs.set_text(n["from"], "From " + (m.get("label") or ""))
        if m.get("link"):
            n["from"].setAttribute("href", m["link"])
        self.ask_part.visible, self.wait_part.visible = bool(m["ask"]), not m["ask"]
        cs.set_text(n["when"], "We ask you about it in %s" % state.plural(m["days_left"], "day"))
        state.set_control_attr(self.note_box, "aria-label", "A private note about how it went")
        state.set_control_attr(self.note_box, "maxlength", "1000")

    def _close(self, outcome):
        r = state.call("close_move", self.item["id"], outcome, self.note_box.text or "", cs.today())
        if r:
            state.toast("Noted. Well done." if outcome == "done" else "Noted. Pick a smaller one next.", "ok")
            self.parent.raise_event("x-moves", moves=r)

    @handle("early_button", "click")
    def early_button_click(self, **event_args):
        self._close("done")

    @handle("done_button", "click")
    def done_button_click(self, **event_args):
        self._close("done")

    @handle("partly_button", "click")
    def partly_button_click(self, **event_args):
        self._close("partly")

    @handle("not_button", "click")
    def not_button_click(self, **event_args):
        self._close("not")

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        r = state.call("remove_move", self.item["id"], cs.today())
        if r:
            self.parent.raise_event("x-moves", moves=r)
