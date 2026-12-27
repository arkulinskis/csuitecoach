from anvil import *

from ._anvil_designer import InvoiceLineTemplate
from ... import state


class InvoiceLine(InvoiceLineTemplate):
    """One line of an invoice being written. item = {n, text, qty, price}; typing writes into the item and tells the page with x-typed."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        for box, key, label, most in ((self.text_box, "text", "What for", 160), (self.qty_box, "qty", "How many", 7), (self.price_box, "price", "Price each", 14)):
            box.text = i.get(key) or ""
            state.set_control_attr(box, "aria-label", "Line %d: %s" % (i["n"], label.lower()))
            state.set_control_attr(box, "maxlength", str(most))
            box.placeholder = label
            box.add_event_handler("change", self._typed)

    def _typed(self, **event_args):
        i = self.item
        i["text"], i["qty"], i["price"] = self.text_box.text or "", self.qty_box.text or "", self.price_box.text or ""
        self.parent.raise_event("x-typed")
