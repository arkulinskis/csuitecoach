from anvil import *
from anvil.js import window

from ._anvil_designer import HomeTemplate
from ... import cs, state


def _greeting():
    h = window.Date().getHours()
    return "Good morning" if h < 12 else "Good afternoon" if h < 18 else "Good evening"


class Home(HomeTemplate):
    """#home (Operate): the member's dashboard from get_dashboard: rank, XP and streak; today's review with the week
    strip; examinations ready; continue where you left off; programs; credentials; case of the day; Honour Roll.
    2026-12-26: the boardroom table on top (Boardroom.dashboard_card), Monday moves (Moves) and the readiness profile."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = state.call("get_dashboard", cs.today())
        if d:
            self._draw(d)

    def _draw(self, d):
        me, n = d["me"], self.dom_nodes
        r = me["rank"]
        first = ((state.me() or {}).get("name") or "").split(" ")[0]
        cs.set_text(n["greeting"], "%s, %s" % (_greeting(), first) if first else _greeting())
        bits = [me["title"]] if me.get("title") else []
        if d["learned"]:
            bits.append(state.plural(d["learned"], "drill") + " learned")
        if d["modules_done"]:
            bits.append(state.plural(d["modules_done"], "module") + " complete")
        if d["credentials"]:
            bits.append(state.plural(len(d["credentials"]), "credential"))
        cs.set_text(n["sub"], " · ".join(bits) if d["learned"] or d["modules_done"] else "Start with one decision. It takes about five minutes a round.")
        cs.set_text(n["rank"], r["rank"])
        cs.set_text(n["xp"], "%d XP" % me["xp"])
        into = 100 if not r["next_at"] else int(round(100.0 * (me["xp"] - r["floor"]) / (r["next_at"] - r["floor"])))
        self.rank_bar.pct = into
        cs.set_text(n["next_rank"], "%d XP to %s" % (r["next_at"] - me["xp"], r["next"]) if r["next"] else "The highest rank")
        n["streak_box"].hidden = not me["streak"]
        cs.set_text(n["streak"], state.plural(me["streak"], "day"))
        self._board(d.get("boardroom"))
        self.moves_panel.add_event_handler("x-moves", self._moves_event)
        self.ask_panel.add_event_handler("x-moves", self._moves_event)
        state.set_control_attr(self.move_box, "aria-label", "One thing you will do at work this week")
        state.set_control_attr(self.move_box, "maxlength", "300")
        self._moves(d.get("moves"))
        # today's review (only when something is due)
        due = d["due"]
        self.due_line.visible = bool(due)
        cs.set_text(n["due"], due)
        cs.set_text(n["due_title"], "Drill is due for review" if due == 1 else "Drills are due for review")
        cs.set_text(n["due_text"], "A few minutes of recall keeps them for months.")
        self.week_panel.items = d["week"]
        tracks = {t["id"]: t for t in d["tracks"]}
        team = d.get("team")
        self.team_panel.visible = bool(team and team["tracks"])
        if team:
            cs.set_text(n["team_title"], "Assigned by %s" % team["team"])
            cs.set_text(n["team_line"], "%s, your team manager, follows your progress in these programs." % team["manager"])
            self.team_tracks_panel.items = [tracks[i] for i in team["tracks"] if i in tracks]
        self.exams_panel.items = [tracks[i] for i in d["ready_exam"] if i in tracks]
        self.exams_panel.visible = bool(d["ready_exam"])
        # continue / up next
        nx = d.get("next")
        self.next_card.visible, self.all_done.visible = bool(nx), not nx
        if nx:
            st = nx["status"]
            n["next_img"].style.backgroundImage = "url(%s)" % cs.photo(nx.get("photo"))
            cs.set_text(n["next_title"], nx["title"])
            cs.set_text(n["next_where"], "%s · %s · Module %d" % ("Continue" if st["pct"] else "Up next", nx["track"], nx["n"]))
            cs.set_text(n["next_summary"], nx["summary"])
            self._step(n["st_read"], st["read"], "Briefing")
            self._step(n["st_drill"], st["learned"] == st["total"], "Drills %d/%d" % (st["learned"], st["total"]))
            self._step(n["st_ch"], st["challenge_passed"], "Challenge")
            go = n["next_go"]
            go.setAttribute("href", "#module/" + nx["id"])
            go.innerHTML = '<i class="ic ic-arrow"></i>' + ("Continue" if st["pct"] else "Begin")
        begun = [t for t in d["tracks"] if t["status"]["started"] or t["status"]["certified"]]
        self.tracks_panel.items = begun or d["tracks"][:3]
        cs.set_text(n["tracks_all"], "All %d programs" % len(d["tracks"]))
        rd = d.get("readiness")
        self.ready_part.visible = bool(rd and rd["counts"]["none"] < len(rd["items"]))   # nothing to show yet: no list of zeros
        if rd:
            self.ready_panel.items = rd["items"]
        self.creds_panel.items = d["credentials"]
        self.no_creds.visible = not d["credentials"]
        self.creds_panel.visible = bool(d["credentials"])
        c = d["case"]
        self.case_tone.text, self.case_tone.role = cs.tone_badge(c["tone"])
        cs.set_text(n["case_where"], "%s · %s" % (c["company"], c["year"]))
        cs.set_text(n["case_title"], c["title"])
        cs.set_text(n["case_summary"], c["summary"])
        n["case_link"].setAttribute("href", "#cases/" + c["id"])
        # Boardroom Call, second-opinion calibration and the 90-day plan (2026-11-20)
        self.call_card.call = d.get("call")
        cal = d.get("calibration")
        self.calib_note.visible = bool(cal)
        if cal:
            diff = cal["diff"]
            who = "Your reviewer scores" if cal["n"] == 1 else "Reviewers score"
            if diff == 0:
                line = "%s you the same as your own marks on average." % who
            else:
                line = "%s you %s %s your own marks on average (%s)." % (
                    who, state.plural(abs(diff), "point"), "below" if diff < 0 else "above", state.plural(cal["n"], "second opinion"))
            cs.set_text(n["calib_text"], line)
        tr = d.get("transition")
        self.ninety_panel.visible = bool(tr)
        if tr:
            if tr["week"] <= 0:
                head = "Your first 90 days start in %s" % state.plural(max(tr.get("days_to_start") or 0, 1), "day")
            elif tr["week"] > tr["weeks"]:
                head = "Your first 90 days are done"
            else:
                head = "Week %d of %d: %s this week" % (tr["week"], tr["weeks"], state.plural(tr["left"], "step"))
            cs.set_text(n["ninety_title"], head)
            self.ninety_bar.pct = int(round(100.0 * len(tr["done"]) / tr["total"])) if tr["total"] else 0
            cs.set_text(n["ninety_text"], "%s · %s · %d of %d steps done" % (
                tr["role_name"], tr["situation_name"], len(tr["done"]), tr["total"]))
        self.honour_panel.items = [dict(h, compact=True) for h in d["honour"]]
        self.honour_part.visible = bool(d["honour"])

    def _board(self, b):
        """The table on the dark plate: the run to go on with, or the next decision to take."""
        n = self.dom_nodes
        self.board_part.visible = bool(b)
        if not b:
            return
        open_, done = b["status"] == "open", b["status"] == "done"
        cs.set_text(n["bd_title"], "%s: round %d" % (b["title"], b["round"]) if open_ else b["title"])
        if open_:
            cs.set_text(n["bd_text"], "%s. %s." % (b["when"], b["round_title"]))
        elif done:
            cs.set_text(n["bd_text"], "%s %d of 6 voted for you. Play it again and see what a different first round changes." % (b["ending"] + ".", b["votes"]))
        else:
            cs.set_text(n["bd_text"], b["you"])
        cs.set_text(n["bd_note"], "%s is an invented company." % b["company"] + (" %d of %d decisions finished." % (b["finished"], b["all"]) if b["finished"] else ""))
        n["bd_go"].setAttribute("href", "#boardroom/" + b["id"])
        cs.set_text(n["bd_go"], "Back to the table" if open_ else "Play it again" if done else "Take your seat")
        self.table.seats = b["seats"]

    # ---- Monday moves
    def _moves(self, m):
        self.ask_panel.items = [x for x in (m or {}).get("open") or [] if x["ask"]]
        self.moves_panel.items = [x for x in (m or {}).get("open") or [] if not x["ask"]]
        self.add_part.visible = bool(m and len(m["open"]) < m["max_open"])
        note = "One thing you will really do. We ask how it went after a week. Only you see this."
        if m and m["closed"]:
            note += " So far you did %d of %d." % (m["kept"], m["closed"])
        cs.set_text(self.dom_nodes["moves_note"], note if m else "This part opens once the app's database is updated.")

    def _moves_event(self, moves=None, **event_args):
        self._moves(moves)

    @handle("move_box", "pressed_enter")
    def move_box_pressed_enter(self, **event_args):
        self.move_button_click()

    @handle("move_button", "click")
    def move_button_click(self, **event_args):
        if state.call("add_move", self.move_box.text or "", "", "", cs.today()):
            self.move_box.text = ""
            self._moves(state.call("my_moves", cs.today()))

    def _step(self, node, ok, label):
        node.className = "ui-badge good" if ok else "ui-badge"
        node.innerHTML = '<i class="ic ic-%s"></i>' % ("check" if ok else "clock")
        node.appendChild(window.document.createTextNode(label))
