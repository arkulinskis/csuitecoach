from anvil import *

from ._anvil_designer import LineTemplate
from ... import cs, state


class Line(LineTemplate):
    """One row of an open list, used by the working pages (memos, clients, tasks, reports ...).
    item = {title, sub, note, href, state (a word on the right), acts: [(key, label, icon or "")], dim}.
    A button tells the list with x-act(key=..., item=...). At most three buttons."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        href = i.get("href")
        n["a"].hidden, n["t"].hidden = not href, bool(href)
        if href:
            n["a"].setAttribute("href", href)
        cs.set_text(n["a" if href else "t"], i.get("title"))
        for key in ("sub", "note"):
            n[key].hidden = not i.get(key)
            cs.set_text(n[key], i.get(key) or "")
        n["st"].hidden = not i.get("state")
        cs.set_text(n["st"], i.get("state") or "")
        if i.get("dim"):
            n["box"].classList.add("dim")
        acts = list(i.get("acts") or [])
        self._keys = [a[0] for a in acts]
        for k, b in enumerate((self.b1, self.b2, self.b3)):
            b.visible = k < len(acts)
            if k < len(acts):
                b.text = acts[k][1]
                b.role = ["btn", "btn-sm"] + ([acts[k][2]] if len(acts[k]) > 2 and acts[k][2] else [])
                state.set_control_attr(b, "aria-label", "%s: %s" % (acts[k][1], i.get("title") or ""))

    def _tell(self, k):
        if self.parent is not None:
            self.parent.raise_event("x-act", key=self._keys[k], item=self.item)

    @handle("b1", "click")
    def b1_click(self, **event_args):
        self._tell(0)

    @handle("b2", "click")
    def b2_click(self, **event_args):
        self._tell(1)

    @handle("b3", "click")
    def b3_click(self, **event_args):
        self._tell(2)
