from anvil import *

from ._anvil_designer import InvoiceRowTemplate
from ... import cs


class InvoiceRow(InvoiceRowTemplate):
    """A line of the printed invoice. item = {text, qty, price, amount, last}: last = the total."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["row"].classList.toggle("total", bool(self.item.get("last")))
        for node, key in (("t", "text"), ("q", "qty"), ("p", "price"), ("a", "amount")):
            cs.set_text(self.dom_nodes[node], self.item.get(key) or "")
