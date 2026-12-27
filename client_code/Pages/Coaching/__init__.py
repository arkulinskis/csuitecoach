import anvil.media
import anvil.server
from anvil import *

from ._anvil_designer import CoachingTemplate
from ... import cs, router, state

PARTS = ["join_part", "home_part", "task_part"]


class Coaching(CoachingTemplate):
    """The client's side of coaching (server_code/Coach.py). #coaching: tasks and coaches; #coaching/<task id>: write, then release;
    #coaching/join/<token>: an invitation (public). Nothing reaches the coach before "Release"."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.member = bool(state.me())
        self.token = ""
        self.t: dict = {}
        self.coaches_panel.add_event_handler("x-act", self._coach_act)
        self._show()
        if args and args[0] == "join":
            self.token = args[1] if len(args) > 1 else ""
            self._join()
        elif not self.member:
            router.remember_after(router.href("coaching", *args))
            router.go("auth")
        elif args:
            self._task(args[0])
        else:
            self._home()

    def _show(self, *names):
        for p in PARTS:
            getattr(self, p).visible = p in names

    # ---------------------------------------------------------------- the invitation
    def _join(self):
        r = anvil.server.call("coaching_invite", self.token)
        n = self.dom_nodes
        if r.get("found") and r.get("joined"):
            router.go("coaching")
            return
        ok = bool(r.get("found"))
        self.offer_part.visible = ok
        if ok:
            c = r["coach"]
            cs.set_text(n["j_title"], "%s invites you to work together" % c["name"])
            cs.set_text(n["j_sub"], (c["practice"] + ". " if c["practice"] else "") + "C-Suite Coach is where people practise hard decisions in writing. This is how it works between the two of you:")
            self.join_button.visible = not r["own"]
            self.join_button.text = "Work with this coach" if self.member else "Create a free account and join"
            if r["own"]:
                cs.set_text(n["j_sub"], "This is your own invitation, as your client sees it.")
        else:
            cs.set_text(n["j_title"], "This invitation doesn't work any more")
            cs.set_text(n["j_sub"], "It was used already, or your coach took it back. Ask them for a new link.")
        self._show("join_part")

    @handle("join_button", "click")
    def join_button_click(self, **event_args):
        if not self.member:
            router.remember_after(router.href("coaching", "join", self.token))
            router.go("auth", "signup")
            return
        if state.call("coaching_join", self.token):
            state.toast("You work together now.", "ok")
            router.go("coaching")

    # ---------------------------------------------------------------- all tasks
    def _home(self):
        r = state.call("coaching_home")
        if not r:
            return
        rows = []
        for t in r["tasks"]:
            word = "Reply from your coach" if t["reply"] else "Released" if t["released"] else "Ended" if not t["active"] or t["removed"] else "To do"
            rows.append({"title": t["title"], "sub": "%s%s" % (t["coach"], ", for " + cs.date(t["due"]) if t["due"] else ""), "href": "#coaching/" + t["id"], "state": word, "dim": not t["active"] or t["removed"]})
        self.tasks_panel.items = rows
        self.no_tasks.visible = not rows
        self.coaches_panel.items = [{"id": c["id"], "title": c["name"], "sub": ("Since " + cs.date(c["joined"])) if c["active"] else "You left",
                                     "acts": [("file", "Download my work", "ic-download")] + ([("leave", "Leave", "btn-ghost")] if c["active"] else [])} for c in r["coaches"]]
        self.no_coaches.visible = not r["coaches"]
        self._show("home_part")

    def _coach_act(self, key="", item={}, **event_args):
        if key == "file":
            r = state.call("coaching_file", item["id"])
            if r:
                anvil.media.download(r["file"])
        elif confirm("Leave %s? They lose sight of your answers and cases at once. You keep everything." % item["title"], title="Leave", buttons=[("Stay", False), ("Leave", True)]) and state.call("coaching_leave", item["id"]):
            self._home()

    # ---------------------------------------------------------------- one task
    def _task(self, task_id):
        r = state.call("coaching_task", task_id)
        if not r:
            router.go("coaching")
            return
        self.draft_box.text = r["task"]["draft"]
        state.set_control_attr(self.draft_box, "maxlength", str(r["text_max"]))
        self._draw(r)
        self._show("task_part")

    def _draw(self, r):
        t, n = r["task"], self.dom_nodes
        self.t = t
        cs.title(t["title"])
        cs.set_text(n["t_title"], t["title"])
        cs.set_text(n["t_sub"], "From %s%s" % (t["coach"], ", for your session on " + cs.date(t["due"], "long") if t["due"] else ""))
        n["t_text"].hidden = not t["text"]
        cs.set_text(n["t_text"], t["text"])
        own, live = t["kind"] == "own", t["active"] and not t["removed"]
        self.draft_part.visible, self.case_part.visible = own, not own
        latest = r.get("latest")
        if not own:
            n["case_link"].setAttribute("href", "#%s/%s" % ("challenge" if t["kind"] == "challenge" else "hostile", t["ref"]))
            cs.set_text(n["case_link"], "Open it again" if latest else "Open the case")
            cs.set_text(n["case_line"], "Answer it there, then come back here to release it." if not latest else "You have answered it. Your latest answer is below.")
        shown = t["answer"] or (latest if not own else None)
        self.latest_part.visible = bool(shown)
        if shown:
            cs.set_text(n["l_head"], "What your coach can read" if t["answer"] else "Your latest answer")
            cs.set_text(n["l_text"], shown["text"])
            cs.set_text(n["l_mark"], shown.get("mark"))
        self.reply_part.visible = bool(t["reply"])
        cs.set_text(n["r_head"], "Reply from " + t["coach"])
        cs.set_text(n["r_text"], t["reply"])
        self.release_button.visible = live and not t["released"]
        self.back_button.visible = bool(t["released"]) and t["active"]
        cs.set_text(n["s_head"], "Released" if t["released"] else "Not released")
        cs.set_text(n["s_text"], ("Your coach can read the copy you released %s. Changes you make now are not in it." % state.ago(t["released"])) if t["released"] else
                    "Your coach can't see your answer, or that you wrote one." if live else "This one is closed. Everything you wrote stays here.")

    @handle("draft_box", "change")
    def draft_box_change(self, **event_args):
        cs.set_text(self.dom_nodes["d_state"], "Not saved yet")

    def _save_draft(self):
        r = state.call("coaching_draft", self.t["id"], self.draft_box.text or "")
        if r:
            cs.set_text(self.dom_nodes["d_state"], "Saved. Only you see it.")
        return bool(r)

    @handle("draft_button", "click")
    def draft_button_click(self, **event_args):
        self._save_draft()

    @handle("release_button", "click")
    def release_button_click(self, **event_args):
        if self.t["kind"] == "own" and not self._save_draft():
            return
        if state.call("coaching_release", self.t["id"], True):
            state.toast("Released. Your coach can read it now.", "ok")
            self._task(self.t["id"])

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        if state.call("coaching_release", self.t["id"], False):
            state.toast("Taken back. Your coach can't read it any more.", "ok")
            self._task(self.t["id"])
