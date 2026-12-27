from anvil import *

from ._anvil_designer import MemoOptionTemplate
from ... import cs, state


class MemoOption(MemoOptionTemplate):
    """One option of a board memo. item = {n, name, good, bad}; typing writes into the item and tells the page with x-typed / x-left."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        cs.set_text(self.dom_nodes["lg"], "Option %d%s" % (i["n"], ", the one you recommend" if i["n"] == 1 else ""))
        for box, key, most in ((self.name_box, "name", 80), (self.good_box, "good", 240), (self.bad_box, "bad", 240)):
            box.text = i.get(key) or ""
            state.set_control_attr(box, "maxlength", str(most))

    def _typed(self):
        i = self.item
        i["name"], i["good"], i["bad"] = self.name_box.text or "", self.good_box.text or "", self.bad_box.text or ""
        self.parent.raise_event("x-typed")

    @handle("name_box", "change")
    def name_box_change(self, **event_args):
        self._typed()

    @handle("good_box", "change")
    def good_box_change(self, **event_args):
        self._typed()

    @handle("bad_box", "change")
    def bad_box_change(self, **event_args):
        self._typed()

    @handle("name_box", "lost_focus")
    def name_box_lost_focus(self, **event_args):
        self.parent.raise_event("x-left")

    @handle("good_box", "lost_focus")
    def good_box_lost_focus(self, **event_args):
        self.parent.raise_event("x-left")

    @handle("bad_box", "lost_focus")
    def bad_box_lost_focus(self, **event_args):
        self.parent.raise_event("x-left")
