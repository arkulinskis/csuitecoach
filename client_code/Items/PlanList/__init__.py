from anvil import *

from ._anvil_designer import PlanListTemplate
from ... import cs

ASKS = {"meetings": "What you heard", "numbers": "The figure", "decisions": "What you decided"}


class PlanList(PlanListTemplate):
    """One checklist of the 90-day plan. item = Transition.lists()[i] + {mine}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        cs.set_text(self.dom_nodes["n"], i["name"])
        self.items_panel.add_event_handler("x-count", self._count)
        self.points = [dict(x, mine=i["mine"], ask=ASKS[i["key"]]) for x in i["items"]]
        self.items_panel.items = self.points
        self._count()

    def _count(self, **event_args):
        items = self.points
        cs.set_text(self.dom_nodes["c"], "%d of %d" % (len([x for x in items if x["done"]]), len(items)) if self.item["mine"] else "")
