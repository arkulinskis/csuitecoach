import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import ModuleTemplate
from ... import cs, lifetime, router, state


class Module(ModuleTemplate):
    """#module/<id>: the public briefing (anyone can read it): Do / Avoid, case files, sources. Members also get the
    three steps beside it: read the briefing (mark_read), drill (#study/<id>), the challenge (#challenge/<id>)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else ""
        if not self.id:
            router.go("tracks")
            return
        self._load()

    def _load(self):
        r = anvil.server.call("get_module", self.id)
        if not r.get("ok"):
            self.hero.set(title="Module not found", crumbs=[["#tracks", "Programs"], [None, "Not found"]])
            self.body.visible, self.missing_part.visible = False, True
            return
        self.missing_part.visible = False
        self.pay_part.visible = bool(r["module"].get("locked"))
        if r["module"].get("locked"):
            self._locked(r["module"])
            return
        self.do_panel.add_event_handler("x-monday", self._monday)
        self._draw(r["module"])

    def _locked(self, m):
        t = m["track"]
        cs.title(m["title"])
        self.body.visible = False
        self.hero.set(photo=m["photo"], title=m["title"], lead=m["summary"],
                      crumbs=[["#tracks", "Programs"], ["#tracks/" + t["id"], t["title"]], [None, "Module %d" % m["n"]]])
        cs.set_text(self.dom_nodes["pay_text"], "Module %d of %d in %s: a briefing with a worked example, %d drills and a written challenge. "
                    "The first module, %s, is free for everyone." % (m["n"], t["count"], t["title"], m["items"], m["first"]["title"]))
        self.dom_nodes["pay_first"].setAttribute("href", "#module/" + m["first"]["id"])

    @handle("pay_button", "click")
    def pay_button_click(self, **event_args):
        lifetime.offer("This module")

    def _monday(self, text="", **event_args):
        r = state.call("add_move", text, self.m["title"], "#module/" + self.id, cs.today())
        if r:
            state.toast("On your list. We will ask how it went in a week.", "ok")

    def _draw(self, m):
        self.m = m
        cs.title(m["title"])
        t = m["track"]
        self.hero.set(photo=m["photo"], title=m["title"], lead=m["summary"],
                      crumbs=[["#tracks", "Programs"], ["#tracks/" + t["id"], t["title"]], [None, "Module %d" % m["n"]]],
                      meta=[["clock", "%d min" % m["minutes"]], ["cards", "%d recall · %d advice calls" % (m["cards"], m["advice"])],
                            ["target", "Challenge: " + m["challenge"]["title"]]])
        self.listen.source = lambda: self.dom_nodes["brief_box"].querySelectorAll(".cs-para")
        self.brief_panel.items = m["briefing"]
        ex = m.get("example")
        self.example_sec.visible = bool(ex)
        if ex:
            cs.set_text(self.dom_nodes["ex_title"], ex["title"])
            cs.set_text(self.dom_nodes["ex_setup"], ex["setup"])
            cs.set_text(self.dom_nodes["ex_result"], ex["result"])
            self.ex_panel.items = [{"n": i, "text": s} for i, s in enumerate(ex["steps"], 1)]
        self.do_panel.items = [{"text": x, "good": True, "monday": bool(m.get("status"))} for x in m["do"]]
        self.dont_panel.items = [{"text": x, "good": False} for x in m["dont"]]
        self.cases_sec.visible = bool(m["cases"])
        self.cases_panel.items = m["cases"]
        self.sources_panel.items = m["sources"]
        st = m.get("status")
        self.read_box.visible = bool(st and not st["read"])
        self.guest_card.visible, self.steps_card.visible = not st, bool(st)
        n = self.dom_nodes
        if not st:
            cs.set_text(n["guest_text"], "Enrol to drill the %d recall items with spaced repetition, take the challenge "
                        "\u201c%s\u201d, and work toward the %s certificate." % (m["items"], m["challenge"]["title"], t["title"]))
            return
        learned = st["learned"] == st["total"]
        cs.set_text(n["mod_of"], "Module %d of %d" % (m["n"], t["count"]))
        self.ring.pct = st["pct"]
        self.complete_box.visible = st["complete"]
        self._dot(self.step1, n["dot1"], st["read"], "I")
        self.read_button.visible = not st["read"]
        self._dot(self.step2, n["dot2"], learned, "II")
        cs.set_text(n["drill_title"], "Drill: %d of %d learned" % (st["learned"], st["total"]))
        cs.set_text(n["drill_text"], "%d mastered. Rate each one honestly." % st["mastered"])
        self.drill_bar.pct = 100.0 * st["learned"] / max(1, st["total"])
        self._link(n["drill_link"], "#study/" + m["id"], "cards", "Drill again" if st["learned"] else "Start drilling",
                   st["read"] and not learned)
        self._dot(self.step3, n["dot3"], st["challenge_passed"], "III")
        cs.set_text(n["ch_title"], "Challenge: " + m["challenge"]["title"])
        cs.set_text(n["ch_text"], ("Best score %d%%" % st["challenge"] + ("" if st["challenge_passed"] else " · 70% to pass"))
                    if st["challenge"] else "A boardroom scenario. 70% to pass.")
        self._link(n["ch_link"], "#challenge/" + m["challenge"]["id"], "target", "Try again" if st["challenge"] else "Take the challenge",
                   learned and not st["challenge_passed"])
        nl = n["next_link"]
        if m.get("next"):
            nl.setAttribute("href", "#module/" + m["next"]["id"])
            cs.set_text(n["next_k"], "Next module")
            cs.set_text(n["next_t"], m["next"]["title"])
        else:
            nl.setAttribute("href", "#tracks/" + t["id"])
            cs.set_text(n["next_k"], "Last module")
            cs.set_text(n["next_t"], "Back to " + t["title"])

    def _dot(self, step, dot, done, numeral):
        step.classes["done"] = bool(done)
        dot.innerHTML = '<i class="ic ic-check"></i><span class="ui-sr">Done</span>' if done else numeral

    def _link(self, a, href, icon, text, primary):
        a.setAttribute("href", href)
        a.className = "ui-btn sm" + (" primary" if primary else "")
        a.innerHTML = '<i class="ic ic-%s"></i>' % icon
        a.appendChild(window.document.createTextNode(text))

    def _mark(self, to_drill):
        r = state.call("mark_read", self.id, cs.today())
        if not r:
            return
        state.toast("Module complete!" if r["module_completed"] else "Briefing read · +10 XP", "ok")
        if r["module_completed"]:
            cs.confetti()
        if to_drill:
            router.go("study", self.id)
        else:
            self._load()

    @handle("read_button", "click")
    def read_button_click(self, **event_args):
        self._mark(False)

    @handle("read_drill_button", "click")
    def read_drill_button_click(self, **event_args):
        self._mark(True)
