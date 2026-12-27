from anvil import *

from ._anvil_designer import MaskRowTemplate
from ... import cs, masking, state


class MaskRow(MaskRowTemplate):
    """A name found in the member's text and what it becomes. item = masking.suggest(...)[i]; changing the kind writes item["kind"] and tells
    the page with x-mask."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        cs.set_text(n["found"], i["found"])
        cs.set_text(n["count"], state.plural(i["count"], "time"))
        self.kind_dd.items = [(name, key) for key, name in masking.KINDS]
        self.kind_dd.selected_value = i["kind"]
        state.set_control_attr(self.kind_dd, "aria-label", "What is %s?" % i["found"])
        cs.set_text(n["to"], "stays" if i["kind"] == "keep" else i["to"])

    @handle("kind_dd", "change")
    def kind_dd_change(self, **event_args):
        self.item["kind"] = self.kind_dd.selected_value
        self.parent.raise_event("x-mask")
