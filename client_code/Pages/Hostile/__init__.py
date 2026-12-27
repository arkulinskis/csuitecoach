import json

import anvil.server
from anvil import *

from ._anvil_designer import HostileTemplate
from ... import cs, lifetime, masking, router, state

KEEP = "hostile_"            # + decision id: a visitor's own texts, kept in this browser until they create an account
DRAFT = "hostile_draft_"     # + decision id: the text being written
PARTS = ["list_part", "locked_part", "play_part"]


class Hostile(HostileTemplate):
    """#hostile: eight decisions to defend (Hostile.py). #hostile/<id>: write the decision, answer three questions that quote your own words,
    then see each question's rule, whether the reply answered it and one strong reply. #hostile/own:<case id>: the member's own case.
    A text can't be changed once it is said. The page says that rules ask the questions, not an AI."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else ""
        self.member = bool(state.me())
        self.st: dict = {}
        self.masked = False
        self._show()
        if self.id:
            self._open()
        else:
            self._list()

    def _show(self, *names):
        for p in PARTS:
            getattr(self, p).visible = p in names

    def _list(self):
        r = state.call("hostile_list")
        if not r:
            return
        self.rows_panel.items = r["items"]
        self.rules_panel.items = [x["rule"] for x in r["rules"]]
        open_one = next((i for i in r["items"] if (i.get("mine") or {}).get("open") and not i["locked"]), None)
        n = self.dom_nodes["list_go"]
        n.setAttribute("href", "#hostile/" + (open_one or r["items"][0])["id"])
        cs.set_text(n, "Carry on: " + open_one["title"] if open_one else "Defend a decision now")
        self._show("list_part")

    # ---------------------------------------------------------------- opening one
    def _stored(self):
        if self.member:
            return None
        try:
            return json.loads(str(state.store_get(KEEP + self.id) or "[]"))
        except Exception:
            return []

    def _keep_mine(self):
        raw = state.store_get(KEEP + self.id) if self.member else None
        if not raw:
            return
        try:
            texts = json.loads(str(raw))
        except Exception:
            texts = []
        if texts:
            r = anvil.server.call("hostile_keep", self.id, texts)
            if r.get("ok") and r.get("saved"):
                state.toast("Your defence is saved in your account.", "ok")
        state.store_set(KEEP + self.id, None)

    def _open(self):
        self._keep_mine()
        r = anvil.server.call("hostile_open", self.id, self._stored())
        if r.get("ok"):
            self._draw(r["state"])
            self._show("play_part")
            return
        if not r.get("item"):
            state.toast(r.get("error") or "That decision doesn't exist.", "error")
            self._list()
            return
        d, n, pay = r["item"], self.dom_nodes, r["locked"] == "lifetime"
        cs.title(d["title"])
        cs.set_text(n["lk_title"], d["title"])
        cs.set_text(n["lk_line"], "Against %s. %s" % (d["director"]["name"], d["director"]["line"]))
        cs.set_text(n["lk_text"], "Two decisions are free. This one is part of lifetime access." if pay or not d["free"] and lifetime.gate_on() else "Open it with a free account, or defend the first one now without one.")
        self.enrol_button.visible, self.offer_button.visible = not pay, pay
        self._show("locked_part")

    # ---------------------------------------------------------------- drawing
    def _draw(self, st):
        self.st = st
        n, d = self.dom_nodes, st["director"]
        cs.title(st["title"])
        cs.set_text(n["title"], st["title"])
        cs.set_text(n["who"], "Your own case. Nobody else reads this." if st["own"] else "You are the %s of %s, an invented company." % (st["role"], st["company"]))
        n["up"].setAttribute("href", "#mine/" + self.id[4:] if st["own"] else "#hostile")
        cs.set_text(n["up"], "Back to your case" if st["own"] else "Hostile directors")
        cs.set_text(n["d_name"], d["name"])
        cs.set_text(n["d_title"], d["title"])
        cs.set_text(n["d_line"], d["line"])
        self.text_panel.items = st["situation"]
        cs.set_text(n["ask"], st["ask"])
        q = st.get("question")
        cs.set_text(n["where"], "It's over. Here is how it went." if st["done"] else "Question %d of %d" % (q["n"], st["questions"]) if q else "Your decision first")
        self.talk_part.visible = bool(st["first"])
        cs.set_text(n["first"], st["first"])
        self.turns_panel.items = [dict(t, own=st["own"]) for t in st["turns"]]
        self.question_part.visible = bool(q)
        if q:
            cs.set_text(n["q_who"], d["name"] + (" asks again" if q["press"] else " asks") if not st["own"] else ("The same question again" if q["press"] else "The director asks"))
            cs.set_text(n["q_text"], q["text"])
        self.write_part.visible, self.end_part.visible = not st["done"], st["done"]
        if not st["done"]:
            cs.set_text(n["box_label"], "Your reply" if q else "What do you recommend? (Write it as you would say it to the board)")
            self.send_button.text = "Reply" if q else "Put it to the board"
            state.set_control_attr(self.answer_box, "maxlength", "2500")
            self.answer_box.text = str(state.store_get(DRAFT + self.id) or "")
            self._count()
            return
        cs.set_text(n["end_head"], ["None of your replies answered the question", "One of your three replies answered the question", "Two of your three replies answered the question",
                                    "All three replies answered the question"][st["held"]])
        self.model_part.visible = bool(st.get("model"))
        cs.set_text(n["model"], st.get("model") or "")
        self.guest_part.visible = not self.member
        s = st.get("study")
        n["study"].hidden = not s
        if s:
            n["study"].setAttribute("href", "#module/" + s["id"])
            cs.set_text(n["study"], "Study: " + s["title"])
        n["back"].setAttribute("href", "#mine/" + self.id[4:] if st["own"] else "#hostile")
        cs.set_text(n["back"], "Back to your case" if st["own"] else "The other decisions")

    def _count(self):
        left = self.st["minimum"] - len((self.answer_box.text or "").strip())
        cs.set_text(self.dom_nodes["count"], "At least %d more characters" % left if left > 0 else "Once you say it, it can't be taken back.")

    @handle("answer_box", "change")
    def answer_box_change(self, **event_args):
        state.store_set(DRAFT + self.id, self.answer_box.text or "")
        self._count()

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        q = self.st.get("question")
        if self.st["own"] and not self.masked:      # a real case: names are replaced here, in the browser, before anything is sent
            typed = self.answer_box.text or ""
            items = masking.suggest(masking.find([typed]))
            if items:
                self.masked = True
                self.answer_box.text = masking.replace(typed, items)
                state.toast("We replaced %s. Read your text once more, then send it." % state.plural(len(items), "name or contact", "names or contacts"))
                return
        self.send_button.enabled = False
        try:
            r = state.call("hostile_say", self.id, self.answer_box.text or "", q["n"] if q else 0, self._stored())
        finally:
            self.send_button.enabled = True
        if not r:
            return
        if r.get("behind"):
            state.toast("You went on in another window. Here is where you are now; what you just typed is still in the box.")
            typed = self.answer_box.text
            self._draw(r["state"])
            self.answer_box.text = typed
            return
        self.masked = False
        state.store_set(DRAFT + self.id, None)
        if not self.member:
            state.store_set(KEEP + self.id, json.dumps(r["texts"]))
        self._draw(r["state"])
        spot = self.dom_nodes["where" if self.st["done"] else "q_who"]
        spot.scrollIntoView(cs.js({"block": "start"}))
        (self.dom_nodes["where"] if self.st["done"] else state.control(self.answer_box)).focus(cs.js({"preventScroll": True}))
        if self.st["done"] and self.st["held"] == 3:
            cs.confetti()

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        if self.member:
            r = state.call("hostile_again", self.id)
            if not r:
                return
            self._draw(r["state"])
        else:
            state.store_set(KEEP + self.id, None)
            self._open()
        self.dom_nodes["where"].scrollIntoView(cs.js({"block": "start"}))

    def _signup(self):
        router.remember_after(router.href("hostile", self.id))
        router.go("auth", "signup")

    @handle("keep_button", "click")
    def keep_button_click(self, **event_args):
        self._signup()

    @handle("enrol_button", "click")
    def enrol_button_click(self, **event_args):
        self._signup()

    @handle("offer_button", "click")
    def offer_button_click(self, **event_args):
        lifetime.offer("All eight hostile directors")
