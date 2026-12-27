from anvil import *

from ._anvil_designer import GroupCardTemplate
from ... import state


class GroupCard(GroupCardTemplate):
    """What somebody shows a peer group, and the house rules with their tick. fill(industries, rules, name, taken); value() -> (name, industry, line, rules)."""

    def fill(self, industries, rules, name="", taken=(), wish=None):
        free = [i for i in industries if i not in taken]
        self.industry_dd.items = [("Pick one", None)] + [(i, i) for i in free]
        self.rules_panel.items = rules
        self.name_box.text = (wish or {}).get("name") or name
        self.line_box.text = (wish or {}).get("line") or ""
        if wish and wish["industry"] in free:
            self.industry_dd.selected_value = wish["industry"]
        state.set_control_attr(self.name_box, "maxlength", "40")
        state.set_control_attr(self.line_box, "maxlength", "140")

    def value(self):
        return self.name_box.text or "", self.industry_dd.selected_value, self.line_box.text or "", bool(self.rules_box.checked)
