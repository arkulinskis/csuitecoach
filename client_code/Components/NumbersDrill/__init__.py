import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import NumbersDrillTemplate
from ... import cs, router, state


class NumbersDrill(NumbersDrillTemplate):
    """An income statement to read (Numbers.py): tap the lines that bother you, write the worry, compare. Used on #numbers/<id> and on the
    landing page. open(id) loads one and returns the server's reply (also a refusal), so the page can show its own locked view.
    set_state / get_state: the page keeps an answered statement open when somebody comes back to it."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.id = ""
        self.sheet: dict = {}
        self.picks: list = []
        self.run = None
        self.next_id = None
        self.answer_part.visible = self.error_box.visible = False
        self.rows_panel.add_event_handler("x-line", self._line)
        state.set_control_attr(self.worry_box, "maxlength", "1200")

    def open(self, drill_id):
        self.id = drill_id
        try:
            r = anvil.server.call_s("numbers_open", drill_id)
        except Exception:
            r = None
        if not r:
            self.ask_part.visible, self.error_box.visible = False, True
            return {"ok": False, "error": "offline"}
        if not r.get("ok"):
            return r
        self.sheet, self.picks, self.run, self.next_id = r["sheet"], [], None, r.get("next")
        s, n = self.sheet, self.dom_nodes
        cs.set_text(n["company"], s["company"])
        cs.set_text(n["what"], "%s. An invented company." % s["what"])
        cs.set_text(n["unit"], s["unit"][:1].upper() + s["unit"][1:])
        for node, period in zip((n["p0"], n["p1"], n["p2"]), s["periods"]):
            cs.set_text(node, period)
        cs.set_text(n["tip"], "Tap up to %s lines, then say it in your own words. One of these statements is fine: that is an answer too." % ["zero", "one", "two", "three"][s["max_picks"]])
        self.worry_box.text = ""
        self.ask_part.visible, self.answer_part.visible, self.error_box.visible = True, False, False
        self._rows([])
        return r

    def _rows(self, key):
        locked = bool(self.answer_part.visible)
        rows, seen_below = [], False
        for r in self.sheet["rows"]:
            first = r["below"] and not seen_below
            seen_below = seen_below or r["below"]
            rows.append(dict(r, periods=self.sheet["periods"], on=r["key"] in self.picks, mark="key" if r["key"] in key else "", locked=locked, first_below=first))
        focus = state.focus_key()
        self.rows_panel.items = rows
        state.refocus(self.rows_panel, focus)

    def _line(self, key=None, **event_args):
        if key in self.picks:
            self.picks.remove(key)
        elif len(self.picks) >= self.sheet["max_picks"]:
            state.toast("Three lines at most. Take one off first.")
            return
        else:
            self.picks.append(key)
        self._rows([])

    @handle("show_button", "click")
    def show_button_click(self, **event_args):
        if not self.sheet:
            return
        text = (self.worry_box.text or "").strip()
        if len(text) < self.sheet["minimum"]:
            state.toast("Say what worries you in a sentence first.", "error")
            state.focus(self.worry_box)
            return
        self.show_button.enabled = False
        try:
            r = state.call("numbers_check", self.id, text, self.picks)
        finally:
            self.show_button.enabled = True
        if not r:
            return
        a, n = r["answer"], self.dom_nodes
        self.run = r.get("run")
        head = "Nothing should worry you here." if a["calm"] else ("Your line is where it shows." if a["hit"] else "Look at this: %s." % " and ".join(a["key_names"]).lower())
        cs.set_text(n["head"], head)
        cs.set_text(n["worry"], a["worry"])
        self.sums_panel.items = a["sums"]
        cs.set_text(n["ask"], a["ask"])
        cs.set_text(n["innocent"], a["innocent"])
        cs.set_text(n["mine"], "“%s”" % text)
        n["study"].setAttribute("href", "#module/" + a["study"]["id"])
        cs.set_text(n["study"], "Study: " + a["study"]["title"])
        n["next"].setAttribute("href", "#numbers/" + self.next_id if self.next_id else "#numbers")
        cs.set_text(n["next"], "Next statement" if self.next_id else "All statements")
        self.rate_part.visible = bool(self.run)
        self.ask_part.visible, self.answer_part.visible = False, True
        self._rows(a["key"])
        n["head"].focus(cs.js({"preventScroll": True}))
        if n["head"].getBoundingClientRect().top > window.innerHeight * .8 or n["head"].getBoundingClientRect().top < 0:
            n["head"].scrollIntoView(cs.js({"block": "center"}))

    def _rate(self, rating):
        if state.call("numbers_rate", self.run, rating, cs.today()):
            self.rate_part.visible = False
            state.toast("Noted. +10 XP", "ok")

    @handle("saw_button", "click")
    def saw_button_click(self, **event_args):
        self._rate("saw")

    @handle("partly_button", "click")
    def partly_button_click(self, **event_args):
        self._rate("partly")

    @handle("missed_button", "click")
    def missed_button_click(self, **event_args):
        self._rate("missed")
