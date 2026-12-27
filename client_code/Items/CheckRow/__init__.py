from anvil import *

from ._anvil_designer import CheckRowTemplate
from ... import cs


class CheckRow(CheckRowTemplate):
    """One stated rule and whether the memo passes it. item = {ok, rule, detail}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        n["box"].classList.add("yes" if i["ok"] else "no")
        n["ic"].classList.add("ic-check" if i["ok"] else "ic-x")
        cs.set_text(n["word"], "Passes." if i["ok"] else "Not yet.")
        cs.set_text(n["rule"], i["rule"] + ".")
        cs.set_text(n["detail"], i["detail"])
