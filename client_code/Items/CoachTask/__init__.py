from anvil import *

from ._anvil_designer import CoachTaskTemplate
from ... import cs, state


class CoachTask(CoachTaskTemplate):
    """A task as the coach sees it: the answer only when the client released it. item = Coach._task(..., True). Tells the page with x-act."""

    def __init__(self, **properties):
        super().__init__(**properties)
        t, n = self.item, self.dom_nodes
        cs.set_text(n["t"], t["title"])
        cs.set_text(n["sub"], "%s, given %s%s" % (t["kind_name"], cs.date(t["created"]), ", for " + cs.date(t["due"]) if t["due"] else ""))
        n["text"].hidden = not t["text"]
        cs.set_text(n["text"], t["text"])
        a = t["answer"]
        self.answer_part.visible = bool(a)
        cs.set_text(n["st"], "" if a else "Not released yet")
        if a:
            cs.set_text(n["when"], "Read the answer, released %s%s" % (state.ago(t["released"]), "" if t["reply"] else " (new)"))
            cs.set_text(n["answer"], a["text"])
            cs.set_text(n["mark"], a.get("mark"))
            self.reply_box.text = t["reply"]
            state.set_control_attr(self.reply_box, "maxlength", "3000")
        state.set_control_attr(self.remove_button, "aria-label", "Take back: " + t["title"])

    @handle("reply_button", "click")
    def reply_button_click(self, **event_args):
        r = state.call("coach_reply", self.item["id"], self.reply_box.text or "")
        if r:
            state.toast("Your client can read it now.", "ok")

    @handle("remove_button", "click")
    def remove_button_click(self, **event_args):
        self.parent.raise_event("x-act", key="remove", item=self.item)
