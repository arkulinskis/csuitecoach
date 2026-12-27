from anvil import *

from ._anvil_designer import WorkTemplate
from ... import cs, state


class Work(WorkTemplate):
    """#work: the door to the tools for a real working week: own case, board memo, 90 days, peer group, coaching, skill record. A member with a
    coach also sees the open tasks here."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = state.call("coaching_home")
        open_ = [t for t in (r or {}).get("tasks") or [] if t["active"] and not t["removed"] and not t["released"]]
        self.coaching_part.visible = bool(r and r["coaches"])
        self.tasks_panel.items = [{"title": t["title"], "sub": "From %s%s" % (t["coach"], ", due " + cs.date(t["due"]) if t["due"] else ""), "href": "#coaching/" + t["id"]} for t in open_[:5]]
