import anvil.server
from anvil import *
from anvil.js import window
import anvil.media

from ._anvil_designer import MemoTemplate
from ... import cs, router, state

KEYS = ["to", "sender", "day", "decision", "why", "risk", "stop", "ask"]


class Memo(MemoTemplate):
    """#memo: the member's board memos (Memos.py); #memo/new and #memo/<id>: write one on the left, the page as it prints on the right.
    The ten rules are worked out on the server and refreshed when a box loses focus. Print css: .ms on one A4 page; a long memo gets smaller
    type (tight / tighter) so that it still fits."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else ""
        self.rev, self.saved = 0, None
        self.boxes = {"to": self.to_box, "sender": self.sender_box, "day": self.day_box, "decision": self.decision_box, "why": self.why_box, "risk": self.risk_box, "stop": self.stop_box,
                      "ask": self.ask_box}
        self.options: list = []
        self.list_part.visible = self.edit_part.visible = False
        r = state.call("memo_list")
        if not r:
            return
        self.most = r["max_options"]
        if not self.id:
            self.rows_panel.items = [{"title": m["title"], "href": "#memo/" + m["id"], "sub": "Changed " + state.ago(m["updated"]), "state": "%d of %d rules pass" % (m["passed"], m["rules"])} for m in r["items"]]
            self.empty.visible = not r["items"]
            self.list_part.visible = True
            return
        for key in KEYS:
            if key != "day":
                state.set_control_attr(self.boxes[key], "maxlength", str(r["limits"][key]))
        state.set_control_attr(self.title_box, "maxlength", str(r["limits"]["title"]))
        state.set_control_attr(self.day_box, "type", "date")
        for box in [self.title_box] + [self.boxes[k] for k in KEYS]:
            box.add_event_handler("change", self._paint)
            box.add_event_handler("lost_focus", self._check)
        self.options_panel.add_event_handler("x-typed", self._paint)
        self.options_panel.add_event_handler("x-left", self._check)
        if self.id == "new":
            me = state.me() or {}
            self._fill({"title": "", "to": "The board", "sender": me.get("name") or "", "day": cs.today(), "options": []}, [])
            self._check()
        else:
            r = state.call("memo_get", self.id)
            if not r:
                router.go("memo")
                return
            self._fill(r["memo"], r["checks"])
        self.edit_part.visible = True

    def _fill(self, m, checks):
        self.title_box.text = m.get("title") or ""
        for key in KEYS:
            self.boxes[key].text = m.get(key) or ""
        given = [dict(o) for o in m.get("options") or []]
        while len(given) < 2:
            given.append({"name": "", "good": "", "bad": ""})
        self._options(given)
        if m.get("id"):
            self.id, self.rev, self.saved = m["id"], m["rev"], True
            cs.title(m["title"])
        self.delete_button.visible = bool(self.saved)
        self._paint()
        self._checks(checks)

    def _options(self, items):
        self.options = [dict(o, n=k + 1) for k, o in enumerate(items)]
        self.options_panel.items = self.options
        self.option_button.visible = len(items) < self.most

    @handle("option_button", "click")
    def option_button_click(self, **event_args):
        self._options([dict(o) for o in self.options] + [{"name": "", "good": "", "bad": ""}])

    def _body(self):
        options = [{k: o.get(k) or "" for k in ("name", "good", "bad")} for o in self.options]
        return dict({k: self.boxes[k].text or "" for k in KEYS}, options=options)

    def _paint(self, **event_args):
        """The page as it prints. Empty parts are left out."""
        b, n = self._body(), self.dom_nodes
        cs.set_text(n["s_title"], self.title_box.text or "Untitled memo")
        head = [("To", b["to"]), ("From", b["sender"]), ("Date", cs.date(b["day"], "long") if b["day"] else "")]
        cs.set_text(n["s_head"], "     ".join("%s: %s" % (k, v) for k, v in head if v))
        for key in ("decision", "why", "risk", "stop", "ask"):
            cs.set_text(n["s_" + key], b[key])
            n["h_" + key].hidden = n["s_" + key].hidden = not b[key].strip()
        shown = [o for o in b["options"] if o["name"] or o["good"] or o["bad"]]
        self.sheet_panel.items = shown
        n["h_options"].hidden = not shown
        size = len(" ".join([b[k] for k in ("decision", "why", "risk", "stop", "ask")] + [v for o in shown for v in o.values()]))
        n["sheet"].className = "ms" + (" tighter" if size > 3600 else " tight" if size > 2300 else "")

    def _check(self, **event_args):
        r = state.call_quiet("memo_check", self._body())
        if r and r.get("ok"):
            self._checks(r["checks"])

    def _checks(self, checks):
        self.checks_panel.items = checks
        cs.set_text(self.dom_nodes["c_head"], "%d of %d rules pass" % (len([c for c in checks if c["ok"]]), len(checks)) if checks else "")

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self._save()

    def _save(self, quiet=False):
        self.save_button.enabled = False
        try:
            r = state.call("memo_save", self.id if self.saved else None, self.title_box.text or "", self._body(), self.rev)
        finally:
            self.save_button.enabled = True
        if not r:
            return False
        self._fill(r["memo"], r["checks"])
        router.replace("memo", self.id)
        if r["copied"]:
            state.toast("This memo was changed in another window too. Yours is saved as a second copy.")
        elif not quiet:
            state.toast("Saved", "ok")
        return True

    def _file(self, form):
        if self._save(quiet=True):
            r = state.call("memo_file", self.id, form)
            if r:
                anvil.media.download(r["file"])

    @handle("docx_button", "click")
    def docx_button_click(self, **event_args):
        self._file("docx")

    @handle("txt_button", "click")
    def txt_button_click(self, **event_args):
        self._file("txt")

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("Delete this memo? It can't be brought back.", title="Delete the memo", buttons=[("Keep it", False), ("Delete", True)]) and state.call("memo_delete", self.id):
            router.go("memo")
