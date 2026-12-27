import anvil.server
from anvil import *

from ._anvil_designer import CircleTemplate
from ... import cs, router, state

PARTS = ["home_part", "join_part", "group_part"]


class Circle(CircleTemplate):
    """#circle: my peer groups, start one, or ask to be matched; #circle/<id>[/<month>]: one group; #circle/join/<token>: an invitation (public).
    Rules live in server_code/Circles.py: five people, five industries, others' takes only after your own, no private messages."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.member = bool(state.me())
        self.mode, self.token, self.g = "start", "", {}
        self.members_panel.add_event_handler("x-act", self._member_act)
        for p in (self.takes_panel, self.comments_panel):
            p.add_event_handler("x-act", self._post_act)
        self._show()
        if args and args[0] == "join":
            self.token = args[1] if len(args) > 1 else ""
            self._join()
        elif not self.member:
            router.remember_after(router.href("circle", *args))
            router.go("auth")
        elif args:
            self._group(args[0], args[1] if len(args) > 1 else None)
        else:
            self._home()

    def _show(self, *names):
        for p in PARTS:
            getattr(self, p).visible = p in names

    # ---------------------------------------------------------------- start or be matched
    def _home(self):
        r = state.call("circle_home")
        if not r:
            return
        self.wish = r["wish"]
        self.mine_part.visible = bool(r["items"])
        self.groups_panel.items = [{"title": g["name"], "href": "#circle/" + g["id"], "sub": "This month: " + g["case"], "state": "Your take is in" if g["posted"] else "Your take is missing"} for g in r["items"]]
        state.set_control_attr(self.title_box, "maxlength", "60")
        self.card.fill(r["industries"], r["rules"], r["name"], wish=r["wish"])
        self._mode("match" if r["wish"] else "start")
        self._show("home_part")

    def _mode(self, mode):
        self.mode = mode
        match = mode == "match"
        self.title_part.visible, self.match_note.visible, self.seen_part.visible = not match, match, match
        for b, on in ((self.tab_start, not match), (self.tab_match, match)):
            b.role = ["seg", "on"] if on else ["seg"]
            state.set_control_attr(b, "aria-pressed", "true" if on else "false")
        self.go_button.text = "Start the group" if not match else ("Change what I wrote" if self.wish else "Put me on the list")
        self.unwish_button.visible = bool(match and self.wish)

    @handle("tab_start", "click")
    def tab_start_click(self, **event_args):
        self._mode("start")

    @handle("tab_match", "click")
    def tab_match_click(self, **event_args):
        self._mode("match")

    @handle("go_button", "click")
    def go_button_click(self, **event_args):
        name, industry, line, rules = self.card.value()
        self.go_button.enabled = False
        try:
            if self.mode == "start":
                r = state.call("circle_create", self.title_box.text or "", name, industry, line, rules)
                if r:
                    state.toast("Your group is ready. Now invite four people.", "ok")
                    router.go("circle", r["id"])
                return
            r = state.call("circle_wish", name, industry, line, rules, bool(self.seen_box.checked))
        finally:
            self.go_button.enabled = True
        if r:
            state.toast("You have a group." if r["matched"] else "You're on the list. We put a group together when five industries are waiting.", "ok")
            self._home()

    @handle("unwish_button", "click")
    def unwish_button_click(self, **event_args):
        if state.call("circle_unwish"):
            state.toast("Your name is off the list.", "ok")
            self._home()

    # ---------------------------------------------------------------- the invitation
    def _join(self):
        r = anvil.server.call("circle_invite", self.token)
        n = self.dom_nodes
        if r.get("mine"):
            router.go("circle", r["mine"])
            return
        found = bool(r.get("found"))
        free = found and r["left"] > 0
        cs.set_text(n["j_title"], "Join “%s”" % r["name"] if found else "This invitation doesn't work any more")
        cs.set_text(n["j_sub"], "Five people from five industries read one business case a month and tell each other what they would do." if free else "This group is full: five people is the most." if found else "Ask the person who sent it for a new link.")
        self.join_form.visible = free and self.member
        self.join_button.visible = free
        self.join_button.text = "Join the group" if self.member else "Create a free account and join"
        if free and self.member:
            cs.set_text(n["j_taken"], "Already here: %s. %s left." % (", ".join(r["taken"]).lower() or "nobody", state.plural(r["left"], "seat")))
            self.join_card.fill(r["industries"], r["rules"], r["my_name"], r["taken"])
        self._show("join_part")

    @handle("join_button", "click")
    def join_button_click(self, **event_args):
        if not self.member:
            router.remember_after(router.href("circle", "join", self.token))
            router.go("auth", "signup")
            return
        r = state.call("circle_join", self.token, *self.join_card.value())
        if r:
            router.go("circle", r["id"])

    # ---------------------------------------------------------------- one group
    def _group(self, circle_id, month=None):
        r = state.call("circle_get", circle_id, month)
        if not r:
            router.go("circle")
            return
        self.g = r
        n, c = self.dom_nodes, r["case"]
        cs.title(r["name"])
        cs.set_text(n["g_name"], r["name"])
        self.month_dd.items = [(cs.date(m + "-01", "month"), m) for m in r["months"]]
        self.month_dd.selected_value = r["month"]
        state.set_control_attr(self.month_dd, "aria-label", "Month")
        cs.set_text(n["c_title"], c["title"])
        n["c_title"].setAttribute("href", "#cases/" + c["id"])
        cs.set_text(n["c_sub"], "%s, %s. The seat: %s. %s" % (c["company"], c["year"], c["role"], c["summary"]))
        now = r["month"] == r["months"][0]
        self.write_part.visible = now and not r["mine"]
        self.past_note.visible = not now and not r["mine"]
        self.talk_part.visible = bool(r["mine"])
        cs.set_text(n["waiting"], "%s posted. You see them after your own take." % state.plural(r["waiting"], "other take") if r["waiting"] else "You are the first this month.")
        state.set_control_attr(self.take_box, "maxlength", "3000")
        state.set_control_attr(self.comment_box, "maxlength", "1200")
        self.takes_panel.items = ([r["mine"]] if r["mine"] else []) + r["takes"]
        self.alone.visible = not r["takes"]
        self.comments_panel.items = r["comments"]
        self.comment_part.visible = now
        rows = [{"id": m["id"], "title": m["name"] + (" (you)" if m["me"] else ""), "sub": m["industry"], "note": m["line"], "acts": [("out", "Ask to leave", "btn-ghost")] if r["owner"] and not m["me"] else []} for m in r["members"]]
        left = r["seats"] - len(rows)
        if left:
            rows.append({"title": state.plural(left, "empty seat"), "sub": "", "dim": True})
        self.members_panel.items = rows
        self.invite_part.visible = bool(r["token"] and left)
        self.newlink_button.visible = r["owner"]
        self.rules_panel.items = r["rules"]
        self._show("group_part")

    @handle("month_dd", "change")
    def month_dd_change(self, **event_args):
        router.go("circle", self.g["id"], self.month_dd.selected_value)

    def _again(self):
        self._group(self.g["id"], self.g["month"])

    @handle("take_button", "click")
    def take_button_click(self, **event_args):
        if state.call("circle_say", self.g["id"], "take", self.take_box.text or ""):
            self.take_box.text = ""
            self._again()

    @handle("comment_button", "click")
    def comment_button_click(self, **event_args):
        if state.call("circle_say", self.g["id"], "comment", self.comment_box.text or ""):
            self.comment_box.text = ""
            self._again()

    def _post_act(self, key="", item={}, **event_args):
        if key == "drop":
            if confirm("Delete what you wrote?", title="Delete", buttons=[("Keep it", False), ("Delete", True)]) and state.call("circle_unsay", item["id"]):
                self._again()
            return
        from ...Dialogs.ReportPost import ReportPost
        reason = alert(ReportPost(reasons=self.g["reasons"]), buttons=[], role="app-dialog")
        if reason and state.call("circle_report", item["id"], reason):
            state.toast("Reported. An admin will read it.", "ok")
            self._again()

    def _member_act(self, key="", item={}, **event_args):
        if confirm("Ask %s to leave? What they wrote here is deleted and they can't join this group again." % item["title"], title="Ask to leave", buttons=[("Cancel", False), ("Remove them", True)]) and \
                state.call("circle_put_out", self.g["id"], item["id"]):
            self._again()

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        cs.copy(cs.app_url("#circle/join/" + self.g["token"]), "Invitation link copied. Send it yourself.")

    @handle("newlink_button", "click")
    def newlink_button_click(self, **event_args):
        r = state.call("circle_new_link", self.g["id"])
        if r:
            self.g["token"] = r["token"]
            state.toast("The old link is dead. Copy the new one.", "ok")

    @handle("leave_button", "click")
    def leave_button_click(self, **event_args):
        if confirm("Leave this group? Everything you wrote in it is deleted.", title="Leave the group", buttons=[("Stay", False), ("Leave", True)]) and state.call("circle_leave", self.g["id"]):
            router.go("circle")
