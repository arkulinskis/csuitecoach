import anvil.media
import anvil.server
from anvil import *

from ._anvil_designer import MondayChoiceTemplate
from ... import cs, state


class MondayChoice(MondayChoiceTemplate):
    """After a member's own answer to a case: which of three courses of action is closest, then what others chose (server_code/Monday.py). Others
    are shown only from real people, and only from 10 of them on; before that it says how many there are."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.id = ""
        self.box.visible = False
        self.bars_panel.add_event_handler("x-choose", self._choose)

    def hide(self):
        self.box.visible = False

    def open(self, challenge_id):
        self.id = challenge_id
        try:
            r = anvil.server.call_s("monday_choice", challenge_id)
        except Exception:
            r = None
        self.box.visible = bool(r and r.get("ok") and r.get("options"))
        if self.box.visible:
            self._draw(r)

    def _draw(self, r):
        t = r.get("tally") or {}
        counts = t.get("counts")
        self.bars_panel.items = [{"n": k, "text": o, "mine": r["mine"] == k, "count": counts[k] if counts else None, "all": t.get("n")} for k, o in enumerate(r["options"])]
        if r["mine"] is None:
            line = "None of them is the right one. You see what others chose after you pick."
        elif counts:
            line = "%d people chose so far. None of the three is marked right." % t["n"]
        else:
            line = "Yours is in. We show what others chose once %d people have answered. So far: %d." % (t["minimum"], t["n"])
        cs.set_text(self.dom_nodes["line"], line)
        self.optin_box.checked = r["optin"]

    def _choose(self, n=0, **event_args):
        r = state.call("monday_choose", self.id, n, cs.today())
        if r:
            self._draw(r)
            state.refocus(self.bars_panel, "choice-%d" % n)

    @handle("optin_box", "change")
    def optin_box_change(self, **event_args):
        r = state.call("monday_optin", bool(self.optin_box.checked))
        if r:
            state.toast("Noted." if r["optin"] else "Taken off.", "ok")

    @handle("calendar_button", "click")
    def calendar_button_click(self, **event_args):
        r = state.call("monday_calendar", cs.today())
        if r:
            anvil.media.download(r["file"])
