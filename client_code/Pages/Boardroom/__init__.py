import json

import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import BoardroomTemplate
from ... import cs, lifetime, router, state

KEEP = "boardroom_"          # + scenario id: a visitor's own rounds, kept in this browser until they create an account
DRAFT = "boardroom_draft_"   # + scenario id: the answer being written
PARTS = ["list_part", "locked_part", "play_part"]


class Boardroom(BoardroomTemplate):
    """#boardroom: the four scenarios (boardroom_list) under the table of the first one.
    #boardroom/<id>: one decision over five rounds (server_code/Boardroom.py). Each round: what came back from earlier
    rounds, the news, a written answer that is committed before anything else shows, six unmarked points to tick, then
    what the answer did to each seat. After round five the board votes, and what was missed can become a Monday move.

    Members' rounds live on the server. A visitor plays the free scenario with the rounds kept in this browser, and
    they are saved (boardroom_keep) the first time the page opens after signing up."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else ""
        self.member = bool(state.me())
        self.st: dict = {}
        self.rounds: list = []
        self._show()
        if self.id:
            self._open()
        else:
            self._list()

    def _show(self, *names):
        for p in PARTS:
            getattr(self, p).visible = p in names

    # ---------------------------------------------------------------- the list
    def _list(self):
        r = state.call("boardroom_list")
        if not r:
            return
        self.rows_panel.items = r["items"]
        first = next((i for i in r["items"] if (i.get("mine") or {}).get("status") == "open"), r["items"][0])
        ex = anvil.server.call_s("boardroom_example")
        step = ex["steps"][-1]
        self.list_table.caption = "An example: %s after five good rounds. Pick a seat to see why they lean that way." % ex["scenario"]
        self.list_table.seats = [dict(s, cares="") for s in step["seats"]]
        n = self.dom_nodes
        n["list_go"].setAttribute("href", "#boardroom/" + first["id"])
        cs.set_text(n["list_go"], "Continue: " + first["title"] if (first.get("mine") or {}).get("status") == "open" else "Start with " + first["title"])
        self._show("list_part")

    # ---------------------------------------------------------------- opening one
    def _open(self):
        self._keep_mine()
        r = anvil.server.call("boardroom_open", self.id, self._stored())
        if not r.get("ok"):
            if not r.get("scenario"):
                state.toast(r.get("error") or "That scenario doesn't exist.", "error")
                self._list()
                return
            self._locked(r)
            return
        self._draw(r["state"])
        self._show("play_part")

    def _stored(self):
        if self.member:
            return None
        try:
            return json.loads(str(state.store_get(KEEP + self.id) or "[]"))
        except Exception:
            return []

    def _keep_mine(self):
        """Signed in now, with rounds played as a visitor in this browser: save them once."""
        raw = state.store_get(KEEP + self.id) if self.member else None
        if not raw:
            return
        try:
            rounds = json.loads(str(raw))
        except Exception:
            rounds = []
        if rounds:
            r = anvil.server.call("boardroom_keep", self.id, rounds)
            if r.get("ok") and r.get("saved"):
                state.toast("Your rounds are saved in your account.", "ok")
        state.store_set(KEEP + self.id, None)

    def _locked(self, r):
        s, n = r["scenario"], self.dom_nodes
        cs.title(s["title"])
        cs.set_text(n["lk_title"], s["title"])
        cs.set_text(n["lk_you"], s["you"])
        pay = r["locked"] == "lifetime"
        cs.set_text(n["lk_text"], "%s at %s, an invented company. Five rounds, about %d minutes. %s" % (
            s["role"], s["company"], s["minutes"], "This one is part of lifetime access. The Acquisition Vote stays free." if pay
            else "Open it with a free account, or play The Acquisition Vote now without one."))
        self.enrol_button.visible, self.offer_button.visible = not pay, pay
        self._show("locked_part")

    # ---------------------------------------------------------------- drawing the state
    def _draw(self, st, just_rated=False):
        self.st = st
        n = self.dom_nodes
        cs.title(st["title"])
        cs.set_text(n["title"], st["title"])
        cs.set_text(n["you"], st["you"])
        cs.set_text(n["who"], "You are the %s of %s, an invented company." % (st["role"], st["company"]))
        self.table.seats = st["seats"]
        done = len(st["past"])
        for i in range(5):
            setattr(n["marks"].querySelector("i:nth-child(%d)" % (i + 1)), "className", "done" if i < done else "now" if i == done and not st["done"] else "")
        rd = st.get("round")
        last = st["past"][-1] if st["past"] else None
        self.table.caption = "The vote is in. Pick a seat to see why it went that way." if st["done"] else "Pick a seat to see why they stand there."
        self.after_part.visible = bool(just_rated and last)
        if just_rated and last:
            self._after(last)
        # the current round waits behind "Next round" while the result of the last one is being read
        self.round_part.visible = bool(rd and not just_rated)
        self.end_part.visible = bool(st["done"] and not just_rated)
        cs.set_text(n["where"], "The vote" if st["done"] else "Round %d of %d. %s" % (rd["n"], st["rounds"], rd["when"]))
        if just_rated and last:
            cs.set_text(n["where"], "Round %d of %d. What your answer did" % (last["n"], st["rounds"]))
        if rd and not just_rated:
            self._round(rd)
        if st["done"] and not just_rated:
            self._end(st)
        shown = st["past"][:-1] if just_rated else st["past"]
        self.past_part.visible = bool(shown)
        self.past_panel.items = shown

    def _round(self, rd):
        n = self.dom_nodes
        self.back_panel.items = rd["back"]
        self.back_part.visible = bool(rd["back"])
        cs.set_text(n["rd_title"], rd["title"])
        self.text_panel.items = rd["text"]
        cs.set_text(n["ask"], rd["ask"])
        writing = self.st["phase"] == "write"
        self.write_part.visible, self.rate_part.visible = writing, not writing
        if writing:
            state.set_control_attr(self.answer_box, "maxlength", "3000")
            self.answer_box.text = str(state.store_get(DRAFT + self.id) or "")
            self._count()
        else:
            cs.set_text(n["mine"], rd["mine"])
            self.points_panel.items = [dict(p, on=False) for p in rd["points"]]

    def _after(self, r):
        n = self.dom_nodes
        names = {s["id"]: s["name"].split(" ")[0] if not s["name"].startswith("Dr ") else s["name"] for s in self.st["seats"]}
        items = []
        for m in r["moves"]:
            up = [names[e["id"]] for e in m["seats"] if e["d"] > 0]
            down = [names[e["id"]] for e in m["seats"] if e["d"] < 0]
            who = " ".join(x for x in ["%s moved towards you." % _and(up) if up else "", "%s moved away." % _and(down) if down else ""] if x)
            items.append(dict(m, who=who))
        items.sort(key=lambda m: (m["good"] == m["did"], not m["good"]))
        cs.set_text(n["af_head"], "You made %d of %d sound points%s" % (r["good_done"], r["good_all"],
                    "" if not r["traps"] else " and walked into %s" % state.plural(r["traps"], "trap")))
        self.moves_panel.items = items
        cs.set_text(n["af_mine"], r["text"])
        cs.set_text(n["af_model"], r["model"])
        f = r.get("fact")
        n["af_fact"].hidden = not f
        if f:
            cs.set_text(n["af_fact_t"], f["text"])
            cs.set_text(n["af_fact_a"], f["source"])
            n["af_fact_a"].setAttribute("href", f["url"])
        n["af_study"].setAttribute("href", "#module/" + r["study"]["id"])
        cs.set_text(n["af_study"], r["study"]["title"])
        self.next_button.text = "Hear the vote" if self.st["done"] else "Next round"

    def _end(self, st):
        e, n = st["ending"], self.dom_nodes
        cs.set_text(n["end_title"], e["title"])
        cs.set_text(n["end_text"], e["text"])
        for k in ("for", "against", "abstain"):
            cs.set_text(n["v_" + k], e[k])
        cs.set_text(n["end_cover"], "Across five rounds your answers made %d of %d sound points and walked into %s. You rated them yourself, so be as "
                    "hard on them as Marcus would be." % (e["covered"], e["covered_of"], state.plural(e["traps"], "trap") if e["traps"] else "no traps")
                    if st["id"] == "vote" else "Across five rounds your answers made %d of %d sound points and walked into %s. You rated them yourself." % (
                        e["covered"], e["covered_of"], state.plural(e["traps"], "trap") if e["traps"] else "no traps"))
        missed = sorted(e["missed"], key=lambda m: not m["good"])[:5]
        self.missed_part.visible = bool(missed)
        self.missed_panel.items = [dict(m, scenario=st["title"], scenario_id=st["id"]) for m in missed]
        self.guest_part.visible = not self.member
        if lifetime.gate_on():
            cs.set_text(self.dom_nodes["keep_text"], "Your five rounds are in this browser only. A free account keeps them. The other three decisions are part of lifetime access.")

    # ---------------------------------------------------------------- playing
    def _count(self):
        t = (self.answer_box.text or "").strip()
        left = self.st["minimum"] - len(t)
        cs.set_text(self.dom_nodes["count"], "At least %d more characters" % left if left > 0 else "Once you commit, it can't be changed.")

    @handle("answer_box", "change")
    def answer_box_change(self, **event_args):
        state.store_set(DRAFT + self.id, self.answer_box.text or "")
        self._count()

    def _send(self, button, fn, value):
        button.enabled = False
        try:
            r = state.call(fn, self.id, value, None if self.member else self._stored(), *([cs.today()] if fn == "boardroom_rate" else []))
        finally:
            button.enabled = True
        if r and not self.member:
            state.store_set(KEEP + self.id, json.dumps(r["rounds"]))
        return r

    @handle("commit_button", "click")
    def commit_button_click(self, **event_args):
        r = self._send(self.commit_button, "boardroom_write", self.answer_box.text or "")
        if r:
            state.store_set(DRAFT + self.id, None)
            self._draw(r["state"])
            self.rate_part.scroll_into_view(smooth=True)

    @handle("rate_button", "click")
    def rate_button_click(self, **event_args):
        r = self._send(self.rate_button, "boardroom_rate", [p["id"] for p in self.points_panel.items if p.get("on")])
        if r:
            self._draw(r["state"], just_rated=True)
            self._top()

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self._draw(self.st)
        self._top()
        if self.st["done"] and self.st["ending"]["key"] == "carried":
            cs.confetti()

    def _top(self):
        self.dom_nodes["where"].scrollIntoView(cs.js({"block": "start"}))
        self.dom_nodes["where"].focus(cs.js({"preventScroll": True}))

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        if self.member:
            r = state.call("boardroom_again", self.id)
            if not r:
                return
            self._draw(r["state"])
        else:
            state.store_set(KEEP + self.id, None)
            self._open()
        self._top()

    def _signup(self):
        router.remember_after(router.href("boardroom", self.id))
        router.go("auth", "signup")

    @handle("keep_button", "click")
    def keep_button_click(self, **event_args):
        self._signup()

    @handle("enrol_button", "click")
    def enrol_button_click(self, **event_args):
        self._signup()

    @handle("offer_button", "click")
    def offer_button_click(self, **event_args):
        lifetime.offer("This Boardroom scenario")


def _and(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
