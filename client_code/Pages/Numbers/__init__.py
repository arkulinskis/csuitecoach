from anvil import *

from ._anvil_designer import NumbersTemplate
from ... import cs, lifetime, router, state


class Numbers(NumbersTemplate):
    """#numbers: twelve invented income statements (Numbers.py). #numbers/<id>: one of them in Components/NumbersDrill. Four are free and need
    no account; the others come with lifetime access."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else ""
        self.list_part.visible = self.play_part.visible = self.locked_part.visible = False
        if self.id:
            self._open()
        else:
            self._list()

    def _list(self):
        r = state.call("numbers_list")
        if r:
            self.rows_panel.items = r["items"]
            self.list_part.visible = True

    def _open(self):
        self.play_part.visible = True
        r = self.drill.open(self.id)
        if r.get("ok"):
            cs.title(r["sheet"]["title"])
            cs.set_text(self.dom_nodes["title"], r["sheet"]["title"])
            return
        self.play_part.visible = False
        if not r.get("item"):
            state.toast(r.get("error") or "That statement doesn't exist.", "error")
            self._list()
            return
        n, pay = self.dom_nodes, r["locked"] == "lifetime"
        cs.set_text(n["lk_title"], r["item"]["title"])
        cs.set_text(n["lk_text"], "Four statements are free for everyone. This one %s." % ("is part of lifetime access" if pay or lifetime.gate_on() else "opens with a free account"))
        self.enrol_button.visible, self.offer_button.visible = not pay, pay
        self.locked_part.visible = True

    @handle("enrol_button", "click")
    def enrol_button_click(self, **event_args):
        router.remember_after(router.href("numbers", self.id))
        router.go("auth", "signup")

    @handle("offer_button", "click")
    def offer_button_click(self, **event_args):
        lifetime.offer("All twelve statements")
