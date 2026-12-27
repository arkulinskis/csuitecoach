from anvil import *

from ._anvil_designer import ExpertAdminTemplate
from ... import cs, state


class ExpertAdmin(ExpertAdminTemplate):
    """Admin, tab Reviewer: one real person and their comments. item = Experts._view + {refs} (id None = the empty form for a new person).
    Tells the page with x-changed."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x = self.item
        cs.set_text(self.dom_nodes["n"], x["name"] or "Add a real person")
        cs.set_text(self.dom_nodes["s"], "Visitors see this person and the comments that are switched on." if x["shown"] else "Not shown to anybody." if x["id"] else "Only somebody who said yes. Nothing appears before you tick both boxes.")
        self.name_box.text, self.role_box.text, self.link_box.text = x["name"], x["role"], x["link"]
        self.agreed_box.checked, self.live_box.checked, self.day_box.text = x["agreed"], x["live"], x["agreed_on"] or ""
        for box in (self.day_box, self.cday_box):
            state.set_control_attr(box, "type", "date")
        self.link_box.placeholder = "https://"
        self.cday_box.text = cs.today()
        self.delete_button.visible = self.comments_part.visible = bool(x["id"])
        self.about_dd.items = [(r["name"], r["key"]) for r in x["refs"]]
        self.comments_panel.items = [{"id": c["id"], "title": c["about"], "note": c["text"], "sub": cs.date(c["day"]), "state": "Shown" if c["live"] and x["shown"] else "Not shown", "c": c,
                                      "acts": [("live", "Switch off" if c["live"] else "Switch on", ""), ("drop", "Delete", "btn-ghost")]} for c in x["comments"]]
        self.comments_panel.add_event_handler("x-act", self._act)

    def _done(self, r):
        if r:
            state.toast("Saved", "ok")
            self.parent.raise_event("x-changed")

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self._done(state.call("admin_expert_save", self.item["id"], self.name_box.text, self.role_box.text, self.link_box.text, bool(self.agreed_box.checked), self.day_box.text, bool(self.live_box.checked)))

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("Delete %s and every comment?" % self.item["name"], title="Delete", buttons=[("Keep", False), ("Delete", True)]):
            self._done(state.call("admin_expert_delete", self.item["id"]))

    @handle("add_button", "click")
    def add_button_click(self, **event_args):
        self._done(state.call("admin_expert_comment", self.item["id"], None, self.about_dd.selected_value, self.text_box.text, self.cday_box.text, True))

    def _act(self, key="", item={}, **event_args):
        c = item["c"]
        if key == "live":
            self._done(state.call("admin_expert_comment", self.item["id"], c["id"], "%s:%s" % (c["kind"], c["ref"]), c["text"], c["day"], not c["live"]))
        else:
            self._done(state.call("admin_expert_uncomment", c["id"]))
