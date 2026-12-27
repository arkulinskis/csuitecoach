from anvil import *

from ._anvil_designer import MineTemplate
from ... import cs, masking, router, state

FIELDS = ["situation", "decision", "by", "people", "options", "unknown", "answer"]
HEADS = {"situation": "What is going on", "decision": "What has to be decided", "by": "By when", "people": "Who is involved", "options": "The options", "unknown": "What isn't known yet",
         "answer": "What I would do"}
PARTS = ["list_part", "write_part", "check_part", "one_part"]


class Mine(MineTemplate):
    """#mine: the member's own cases (OwnCases.py). #mine/new and #mine/<id>.
    Writing happens in two steps: the text with real names stays in this page (never stored, never sent); masking.py finds the names here in
    the browser; the member reads the replaced text, ticks that it is clean, and only that version goes to the server."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else ""
        self.case: dict = {}
        self.items: list = []
        self.boxes = {"situation": self.situation_box, "decision": self.decision_box, "by": self.by_box, "people": self.people_box, "options": self.options_box, "unknown": self.unknown_box,
                      "answer": self.answer_box}
        self.mask_panel.add_event_handler("x-mask", self._remask)
        self.ask_panel.add_event_handler("x-tick", self._tick)
        self._show()
        r = state.call("own_list")
        if not r:
            return
        self.kind_dd.items = [(k["name"], k["key"]) for k in r["kinds"]]
        for key in FIELDS:
            state.set_control_attr(self.boxes[key], "maxlength", str(r["limits"][key]))
        state.set_control_attr(self.title_box, "maxlength", str(r["limits"]["title"]))
        if self.id == "new":
            self._show("write_part")
        elif self.id:
            self._one()
        else:
            self.rows_panel.items = [{"title": c["title"], "href": "#mine/" + c["id"], "sub": "%s, changed %s" % (c["kind_name"], state.ago(c["updated"])),
                                      "state": "Your coach can read it" if c["shared"] else "" if c["answered"] else "No decision yet"} for c in r["items"]]
            self.empty.visible = not r["items"]
            self._show("list_part")

    def _show(self, *names):
        for p in PARTS:
            getattr(self, p).visible = p in names

    # ---------------------------------------------------------------- one case
    def _one(self):
        r = state.call("own_get", self.id)
        if not r:
            router.go("mine")
            return
        self._draw(r["case"], r["shared"], r["coaches"])

    def _draw(self, c, shared, coaches=None):
        self.case = c
        n = self.dom_nodes
        cs.title(c["title"])
        cs.set_text(n["o_title"], c["title"])
        cs.set_text(n["o_sub"], "%s. Only you can read this%s. Changed %s." % (c["kind_name"], " and one coach" if shared else "", state.ago(c["updated"])))
        self.parts_panel.items = [{"head": HEADS[k], "text": c[k]} for k in FIELDS if c[k]]
        n["defend"].setAttribute("href", "#hostile/own:" + c["id"])
        self.ask_panel.items = [{"n": k, "text": t, "on": c["marks"][k]} for k, t in enumerate(c["ask"])]
        self.help_panel.items = [{"title": m["title"], "sub": "Module", "href": "#module/" + m["id"]} for m in c["study"]] + [{"title": x["title"], "sub": "Casebook", "href": "#cases/" + x["id"]} for x in c["cases"]]
        if coaches is not None:
            self.share_part.visible = bool(coaches)
            self.share_dd.items = [("Nobody", None)] + [(x["name"], x["id"]) for x in coaches]
            self.share_dd.selected_value = shared
            state.set_control_attr(self.share_dd, "aria-label", "Who may read this case")
        self._show("one_part")

    def _tick(self, n=0, on=False, **event_args):
        state.call("own_mark", self.case["id"], n, on)

    @handle("share_dd", "change")
    def share_dd_change(self, **event_args):
        r = state.call("own_share", self.case["id"], self.share_dd.selected_value)
        if r:
            state.toast("Your coach can read this case now." if r["shared"] else "Only you can read this case now.", "ok")
            self._draw(self.case, r["shared"])

    @handle("edit_button", "click")
    def edit_button_click(self, **event_args):
        c = self.case
        self.title_box.text, self.kind_dd.selected_value = c["title"], c["kind"]
        for key in FIELDS:
            self.boxes[key].text = c[key]
        cs.set_text(self.dom_nodes["w_title"], "Change your case")
        self._show("write_part")
        self._top(self.write_part)

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if not confirm("Delete “%s” and every defence you wrote about it? Nobody can bring it back." % self.case["title"], title="Delete for good", buttons=[("Keep it", False), ("Delete", True)]):
            return
        if state.call("own_delete", self.case["id"]):
            state.toast("Deleted.", "ok")
            router.go("mine")

    # ---------------------------------------------------------------- writing, checking, saving
    def _texts(self):
        return [self.title_box.text or ""] + [self.boxes[k].text or "" for k in FIELDS]

    @handle("find_button", "click")
    def find_button_click(self, **event_args):
        if len((self.situation_box.text or "").strip()) < 40:
            state.toast("Describe the situation in a few sentences first.", "error")
            state.focus(self.situation_box)
            return
        self.items = masking.suggest(masking.find(self._texts()))
        self.sure_box.checked = False
        self._remask()
        self._show("check_part")
        self._top(self.check_part)

    def _remask(self, **event_args):
        masking.suggest(self.items)
        self.mask_panel.items = self.items
        self.mask_panel.visible = bool(self.items)
        cs.set_text(self.dom_nodes["c_lead"], "We found %s and replaced %s below. The list on the right of each says what it is: change it if we got it wrong." % (
            state.plural(len(self.items), "name or contact", "names and contacts"), "it" if len(self.items) == 1 else "them") if self.items
            else "We found no names. A rule can miss one, so read the text yourself.")
        shown = [masking.replace(t, self.items) for t in self._texts()]
        lines = [shown[0] or "My case", ""]
        for key, text in zip(FIELDS, shown[1:]):
            if text.strip():
                lines += [HEADS[key] + ":", text.strip(), ""]
        cs.set_text(self.dom_nodes["out"], "\n".join(lines).strip())

    @handle("more_button", "click")
    def more_button_click(self, **event_args):
        word = (self.more_box.text or "").strip()
        n = sum(t.count(word) for t in self._texts()) if len(word) > 1 else 0
        if not n:
            state.toast("That word isn't in your text. Capital letters count.", "error")
            return
        if not any(i["found"] == word for i in self.items):
            self.items = self.items + [{"found": word, "kind": "company", "count": n, "to": ""}]
        self.more_box.text = ""
        self._remask()

    @handle("more_box", "pressed_enter")
    def more_box_pressed_enter(self, **event_args):
        self.more_button_click()

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self._show("write_part")
        self._top(self.write_part)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        if not self.sure_box.checked:
            state.toast("Read the text and tick the box first.", "error")
            state.focus(self.sure_box)
            return
        clean = [masking.replace(t, self.items) for t in self._texts()]
        body = dict(zip(FIELDS, clean[1:]))
        self.save_button.enabled = False
        try:
            r = state.call("own_save", self.case["id"] if self.case else None, clean[0], self.kind_dd.selected_value, body, self.case["rev"] if self.case else 0, True)
        finally:
            self.save_button.enabled = True
        if not r:
            return
        state.toast("This case was changed in another window too. Yours is saved as a second copy." if r["copied"] else "Saved. Only you can read it.", "ok")
        router.go("mine", r["case"]["id"])

    def _top(self, part):
        part.scroll_into_view(smooth=False)
