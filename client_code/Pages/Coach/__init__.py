from anvil import *

from ._anvil_designer import CoachTemplate
from ... import cs, lifetime, router, state

PARTS = ["start_part", "home_part", "client_part"]


class Coach(CoachTemplate):
    """#coach: the desk of an independent coach (server_code/Coach.py). #coach/<client id>: one client: tasks and released answers, their shared
    cases, private notes, invoices. No message is ever sent: the coach copies the invitation link."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else ""
        self.rev = 0
        self.d: dict = {}
        self.clients_panel.add_event_handler("x-act", self._client_act)
        self.tasks_panel.add_event_handler("x-act", self._task_act)
        self._show()
        if self.id:
            self._client()
        else:
            self._home()

    def _show(self, *names):
        for p in PARTS:
            getattr(self, p).visible = p in names

    # ---------------------------------------------------------------- the desk
    def _home(self):
        r = state.call("coach_home")
        if not r:
            return
        self.d = r
        n = self.dom_nodes
        state.set_control_attr(self.name_box, "maxlength", "80")
        state.set_control_attr(self.practice_box, "maxlength", "120")
        state.set_control_attr(self.label_box, "maxlength", "60")
        if not r["started"]:
            self.name_box.text = r["name"]
            s = lifetime.status()
            cs.set_text(n["price_line"], "One client at a time is free. Up to %d come with lifetime access%s." % (r["most"], ", $%d once" % s["price"] if s.get("price") and s.get("gate") else ""))
            self._show("start_part")
            return
        cs.set_text(n["h_name"], r["name"])
        cs.set_text(n["h_sub"], r["practice"] or "Your coaching desk")
        rows = []
        for c in r["clients"]:
            if c["status"] == "invited":
                rows.append({"id": c["id"], "token": c["token"], "title": c["label"], "sub": "Invited. The link works once.", "acts": [("copy", "Copy link", "ic-copy"), ("drop", "Take back", "btn-ghost")]})
            elif c["status"] == "active":
                rows.append({"id": c["id"], "title": c["label"], "sub": "%s. %s given" % (c["name"], state.plural(c["tasks"], "case")), "href": "#coach/" + c["id"],
                             "state": state.plural(c["to_read"], "new answer") if c["to_read"] else ""})
            else:
                rows.append({"id": c["id"], "title": c["label"], "sub": "Left " + cs.date(c["ended"]), "href": "#coach/" + c["id"], "dim": True})
        self.clients_panel.items = rows
        self.no_clients.visible = not rows
        cs.set_text(n["used"], "%d of %d in use." % (r["used"], r["most"]) if r["unlocked"] else "One client at a time is free, invitations count. You have %d." % r["used"])
        self._show("home_part")

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        if state.call("coach_start", self.name_box.text or "", self.practice_box.text or ""):
            self._home()

    @handle("rename_button", "click")
    def rename_button_click(self, **event_args):
        self.name_box.text, self.practice_box.text = self.d["name"], self.d["practice"]
        self.start_button.text = "Save"
        self._show("start_part")

    @handle("invite_button", "click")
    def invite_button_click(self, **event_args):
        import anvil.server
        r = anvil.server.call("coach_invite", self.label_box.text or "")
        if not r.get("ok"):
            if r.get("locked"):
                lifetime.offer("Coaching more than one client")
            else:
                state.toast(r["error"], "error")
            return
        self.label_box.text = ""
        self._home()
        self._copy(r["client"]["token"])

    def _copy(self, token):
        cs.copy(cs.app_url("#coaching/join/" + token), "Invitation link copied. Send it to your client yourself.")

    def _client_act(self, key="", item={}, **event_args):
        if key == "copy":
            self._copy(item["token"])
        elif confirm("Take back the invitation for %s? The link stops working." % item["title"], title="Take it back", buttons=[("Keep it", False), ("Take back", True)]) and state.call("coach_end", item["id"]):
            self._home()

    # ---------------------------------------------------------------- one client
    def _client(self):
        r = state.call("coach_client", self.id)
        if not r:
            router.go("coach")
            return
        self.d = r
        c, n = r["client"], self.dom_nodes
        active = c["status"] == "active"
        cs.title(c["label"])
        cs.set_text(n["c_name"], c["label"])
        cs.set_text(n["c_sub"], "%s, with you since %s." % (c["name"], cs.date(c["joined"], "long")) if active else "No longer with you since %s. Their answers went with them." % cs.date(c["ended"], "long"))
        self.tasks_panel.items = r["tasks"]
        self.no_tasks.visible = not r["tasks"]
        self.give_part.visible = self.end_button.visible = active
        self.forget_button.visible = not active
        self.what_dd.items = [("A question of my own", "own:")] + [(x["name"], x["key"]) for x in r["choices"]]
        self._what()
        state.set_control_attr(self.own_title_box, "maxlength", "120")
        state.set_control_attr(self.own_text_box, "maxlength", "6000")
        state.set_control_attr(self.due_box, "type", "date")
        state.set_control_attr(self.notes_box, "maxlength", str(r["notes_max"]))
        self.shared_part.visible = bool(r["shared"])
        self.shared_panel.items = r["shared"]
        self.notes_box.text, self.rev = r["notes"], r["rev"]
        self.inv_panel.items = [{"title": "Invoice " + i["number"], "sub": "%s %s, %s" % (i["total"], i["currency"], cs.date(i["day"])), "href": "#invoices/" + i["id"], "state": "Void" if i["void"] else ""} for i in r["invoices"]]
        n["new_inv"].setAttribute("href", "#invoices/new/" + self.id)
        self._show("client_part")

    def _what(self):
        own = (self.what_dd.selected_value or "own:") == "own:"
        self.own_part.visible = own
        cs.set_text(self.dom_nodes["text_label"], "Your question" if own else "A line to go with it (optional)")

    @handle("what_dd", "change")
    def what_dd_change(self, **event_args):
        self._what()

    @handle("give_button", "click")
    def give_button_click(self, **event_args):
        kind, _sep, ref = (self.what_dd.selected_value or "own:").partition(":")
        r = state.call("coach_assign", self.id, kind, ref or None, self.own_title_box.text or "", self.own_text_box.text or "", self.due_box.text or None)
        if r:
            state.toast("Given. Tell your client it's there.", "ok")
            self.own_title_box.text = self.own_text_box.text = self.due_box.text = ""
            self._client()

    def _task_act(self, key="", item={}, **event_args):
        if confirm("Take “%s” off the list? Your client keeps what they wrote." % item["title"], title="Take it back", buttons=[("Keep it", False), ("Take back", True)]) and state.call("coach_unassign", item["id"]):
            self._client()

    @handle("notes_button", "click")
    def notes_button_click(self, **event_args):
        r = state.call("coach_notes", self.id, self.notes_box.text or "", self.rev)
        if r:
            self.notes_box.text, self.rev = r["notes"], r["rev"]
            cs.set_text(self.dom_nodes["notes_state"], "Saved. Your other window had newer notes: both are here now." if r["merged"] else "Saved")

    @handle("notes_box", "change")
    def notes_box_change(self, **event_args):
        cs.set_text(self.dom_nodes["notes_state"], "Not saved yet")

    @handle("end_button", "click")
    def end_button_click(self, **event_args):
        if confirm("Stop working with %s here? You lose sight of their answers at once. They keep them. Your notes and invoices stay." % self.d["client"]["label"], title="Stop working together",
                   buttons=[("Cancel", False), ("Stop", True)]) and state.call("coach_end", self.id):
            self._client()

    @handle("forget_button", "click")
    def forget_button_click(self, **event_args):
        if confirm("Delete your notes and your name for this client? Invoices stay.", title="Delete notes", buttons=[("Keep them", False), ("Delete", True)]) and state.call("coach_forget", self.id):
            self._client()
