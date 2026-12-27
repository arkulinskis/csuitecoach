"""The Boardroom (2026-12-26): one decision over five rounds, where earlier answers come back, ending in a board vote.

How a round works: the member WRITES a decision and commits it; only then do the six points come (good moves and traps,
mixed and unmarked). They tick what their own answer really said. The ticks move six stakeholders towards the table or
away from it, and some of them return in later rounds ("back" in content_boardroom.py). After round five each seat votes.
No multiple choice: nothing can be ticked before something is written, and the answer can't be changed afterwards.

Everything is worked out again from the saved answers on every call (state_of), so the browser never sends a score.
Members: table boardroom_runs (user, scenario, rounds, started, updated, finished, votes, ending, is_demo).
  rounds = [{"r": round id, "text": the answer, "ticks": [move ids] or None while not yet rated}]
Visitors: the free scenario only; their browser keeps `rounds` and sends it along (nothing about them is stored), and
boardroom_keep saves it when they create an account.
"""
import hashlib

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import common as C
from . import Curriculum as K
from . import Lifetime
from .content_boardroom import MONDAY, SCENARIOS

BY_ID = {s["id"]: s for s in SCENARIOS}
LIMIT = 3               # a seat leans from -3 (away) to +3 (in)
MIN_TEXT, MAX_TEXT = 60, 3000
ROUND_XP, FINISH_XP = 8, 40
ENDINGS = ("carried", "narrow", "deferred", "lost")


# ------------------------------------------------------------------------------------------- the rules
def _shuffled(sid, round_):
    """The round's six moves in a fixed mixed order (the same on every visit)."""
    return sorted(round_["moves"], key=lambda m: hashlib.md5(("%s/%s" % (sid, m[0])).encode()).hexdigest())


def clean_rounds(sc, rounds):
    """The rounds a browser or the table hands over, cut down to what the rules allow: in order, known moves only."""
    out = []
    for i, r in enumerate(rounds if isinstance(rounds, (list, tuple)) else []):
        if i >= len(sc["rounds"]) or not isinstance(r, dict):
            break
        rd = sc["rounds"][i]
        text = C.text(r.get("text"), MAX_TEXT, multiline=True)
        if r.get("r") != rd["id"] or len(text) < MIN_TEXT:
            break
        ticks = r.get("ticks")
        ids = [m[0] for m in rd["moves"]]
        if ticks is None:
            out.append({"r": rd["id"], "text": text, "ticks": None})
            break
        out.append({"r": rd["id"], "text": text, "ticks": [m for m in ids if m in ticks] if isinstance(ticks, (list, tuple)) else []})
    return out


def vote_of(lean):
    return "for" if lean >= 1 else "against" if lean < 0 else "abstain"


def ending_of(votes_for, votes_against):
    if votes_for >= 5:
        return "carried"
    if votes_for > votes_against and votes_for >= 3:
        return "narrow"
    if votes_for >= 2 and votes_for >= votes_against:
        return "deferred"
    return "lost"


def play(sc, rounds):
    """Run the saved rounds through the rules: where every seat stands, why, and what each round showed."""
    lean = {s["id"]: s["start"] for s in sc["seats"]}
    log = {s["id"]: [] for s in sc["seats"]}
    ticked, past = set(), []

    def shift(effects, why, no):
        for seat, d in effects.items():
            before = lean[seat]
            lean[seat] = max(-LIMIT, min(LIMIT, before + d))
            log[seat].append({"round": no, "d": d, "why": why})

    def returns(rd, no):
        out = []
        for mid, did, text, effects in rd["back"]:
            if (mid in ticked) == did:
                shift(effects, text, no)
                out.append({"text": text, "good": sum(effects.values()) > 0})
        return out

    back, current = [], None
    for no, rd in enumerate(sc["rounds"], 1):
        back = returns(rd, no)
        mine = rounds[no - 1] if no <= len(rounds) else None
        if mine is None or mine["ticks"] is None:
            current = (no, rd, back, mine)
            break
        did = set(mine["ticks"])
        moves = []
        for mid, text, good, effects, why in _shuffled(sc["id"], rd):
            if mid in did:
                shift(effects, text, no)
            moves.append({"id": mid, "text": text, "good": good, "did": mid in did, "why": why,
                          "seats": [{"id": s, "d": d} for s, d in effects.items()]})
        ticked |= did
        past.append({"n": no, "id": rd["id"], "when": rd["when"], "title": rd["title"], "text": mine["text"], "ask": rd["ask"],
                     "back": back, "moves": moves, "model": rd["model"], "study": _study(rd["study"]), "fact": _fact(rd["fact"]),
                     "good_done": sum(1 for m in moves if m["good"] and m["did"]), "good_all": sum(1 for m in moves if m["good"]),
                     "traps": sum(1 for m in moves if not m["good"] and m["did"]), "leans": dict(lean)})
    return {"lean": lean, "log": log, "past": past, "current": current}


def _study(module_id):
    m = K.MODULES[module_id]
    return {"id": module_id, "title": m["title"], "track": K.TRACK_BY_ID[m["track"]]["title"]}


def _fact(f):
    return {"text": f[0], "source": f[1], "url": f[2]} if f else None


def brief(sc):
    return {"id": sc["id"], "title": sc["title"], "company": sc["company"], "role": sc["role"], "you": sc["you"], "photo": sc["photo"],
            "minutes": sc["minutes"], "free": sc["free"], "rounds": len(sc["rounds"]), "decision": sc["decision"]}


def state_of(sc, rounds):
    """Everything the page draws. A round's six points are only in it once an answer to that round is saved."""
    p = play(sc, rounds)
    out: dict = dict(brief(sc), past=p["past"], done=p["current"] is None, ending=None, round=None, phase="done", minimum=MIN_TEXT)
    seats: list = [{"id": s["id"], "name": s["name"], "title": s["title"], "cares": s["cares"], "lean": p["lean"][s["id"]],
                       "log": p["log"][s["id"]], "vote": None} for s in sc["seats"]]
    out["seats"] = seats
    if p["current"] is not None:
        no, rd, back, mine = p["current"]
        out["phase"] = "rate" if mine else "write"
        out["round"] = {"n": no, "id": rd["id"], "when": rd["when"], "title": rd["title"], "text": list(rd["text"]), "ask": rd["ask"], "back": back,
                        "mine": mine["text"] if mine else "",
                        "points": [{"id": m[0], "text": m[1]} for m in _shuffled(sc["id"], rd)] if mine else []}
        return out
    for s in seats:
        s["vote"] = vote_of(s["lean"])
    yes, no_ = sum(s["vote"] == "for" for s in seats), sum(s["vote"] == "against" for s in seats)
    key = ending_of(yes, no_)
    missed = [dict(m, round=r["n"], study=r["study"], monday=MONDAY.get(m["id"], "")) for r in p["past"] for m in r["moves"] if m["good"] != m["did"]]
    out["ending"] = {"key": key, "title": sc["endings"][key][0], "text": sc["endings"][key][1], "for": yes, "against": no_,
                     "abstain": len(seats) - yes - no_, "missed": missed,
                     "covered": sum(r["good_done"] for r in p["past"]), "covered_of": sum(r["good_all"] for r in p["past"]),
                     "traps": sum(r["traps"] for r in p["past"])}
    return out


# ------------------------------------------------------------------------------------------- who may open what
def may_open(sc, user):
    """The free scenario: everyone. The others: an account, and lifetime access once it is sold (accounts from before keep it)."""
    if sc["free"]:
        return None
    if user is None:
        return "account"
    return None if Lifetime.unlocked(user, was_free=True) else "lifetime"


def _refuse(sc, why):
    r = C.fail("Create a free account to open this one." if why == "account" else Lifetime.LOCKED_MESSAGE)
    return dict(r, locked=why, scenario=brief(sc))


def _scenario(sid):
    return BY_ID.get(sid) if isinstance(sid, str) else None


def _open_run(user, sid):
    for r in app_tables.boardroom_runs.search(tables.order_by("started", ascending=False), user=user, scenario=sid, finished=None):
        return r
    return None


def _last_run(user, sid):
    for r in app_tables.boardroom_runs.search(tables.order_by("started", ascending=False), user=user, scenario=sid):
        return r
    return None


def summary(user):
    """{scenario id: {status, round, votes, ending, best}} for one member."""
    out = {}
    for r in app_tables.boardroom_runs.search(tables.order_by("started", ascending=True), user=user):
        sc = _scenario(r["scenario"])
        if sc is None:
            continue
        o = out.setdefault(sc["id"], {"status": "", "round": 0, "votes": None, "ending": None, "best": None, "times": 0})
        if r["finished"] is None:
            o["status"], o["round"] = "open", len([x for x in (r["rounds"] or []) if x.get("ticks") is not None]) + 1
        else:
            o["status"], o["votes"], o["ending"] = "done", int(r["votes"] or 0), r["ending"]
            o["times"] += 1
            o["best"] = max(o["best"] or 0, int(r["votes"] or 0))
    return out


# ------------------------------------------------------------------------------------------- callables
@anvil.server.callable
def boardroom_list():
    """Public: the scenarios, with a member's own runs, and why one is locked for this person (None = open)."""
    me = C.me()
    mine = {}
    if me is not None:
        try:
            mine = summary(me)
        except AttributeError as e:  # the table is new: missing until the Schema Mismatch is accepted
            print("boardroom_list: %r" % (e,))
    return C.ok(items=[dict(brief(s), locked=may_open(s, me), mine=mine.get(s["id"])) for s in SCENARIOS], signed_in=me is not None)


@anvil.server.callable
def boardroom_example():
    """Public: the labelled example on the landing page: the free scenario played by an invented member, round by round."""
    sc = SCENARIOS[0]
    good = {"r1": ["v-chair", "v-sceptic", "v-walk"], "r2": ["v-tell", "v-reprice", "v-friday"], "r3": ["v-hour", "v-same", "v-staff"],
            "r4": ["v-first", "v-against", "v-believe"], "r5": ["v-same94", "v-stop", "v-silent"]}
    steps, rounds = [], []
    names = {s["id"]: s["name"] for s in sc["seats"]}

    def snap(p, title, did):
        return {"title": title, "did": did, "seats": [
            {"id": s["id"], "name": names[s["id"]], "title": s["title"], "lean": p["lean"][s["id"]],
             "why": p["log"][s["id"]][-1]["why"] if p["log"][s["id"]] else s["cares"]} for s in sc["seats"]]}

    steps.append(snap(play(sc, []), "Before you say a word", []))
    for rd in sc["rounds"]:
        rounds.append({"r": rd["id"], "text": "x" * MIN_TEXT, "ticks": good[rd["id"]]})
        steps.append(snap(play(sc, rounds), rd["title"], [m[1] for m in rd["moves"] if m[0] in good[rd["id"]]]))
    return C.ok(company=sc["company"], scenario=sc["title"], steps=steps)


@anvil.server.callable
def boardroom_open(scenario_id, rounds=None):
    """The member's current run (or their last finished one), or a visitor's own rounds from their browser."""
    sc = _scenario(scenario_id)
    if sc is None:
        return C.fail("That scenario doesn't exist.")
    me = C.me()
    if me is None:
        why = may_open(sc, None)
        return _refuse(sc, why) if why else C.ok(state=state_of(sc, clean_rounds(sc, rounds)))
    run = _open_run(me, sc["id"]) or _last_run(me, sc["id"])
    why = may_open(sc, me)
    if why and (run is None or run["finished"] is None):
        return _refuse(sc, why)   # a finished run stays readable for good
    return C.ok(state=state_of(sc, clean_rounds(sc, run["rounds"] if run else [])))


def _step(scenario_id, rounds, change, client_day=None):
    """One change to a run: change(sc, rounds) -> an error message, or None after editing `rounds` in place."""
    sc = _scenario(scenario_id)
    if sc is None:
        return C.fail("That scenario doesn't exist.")
    me = C.me()
    why = may_open(sc, me)
    if why:
        return _refuse(sc, why)
    if C.rate_limited("boardroom", 120, 3600):
        return C.fail("That's a lot of decisions in one hour. Take a break and come back.")
    if me is None:
        mine = clean_rounds(sc, rounds)
        problem = change(sc, mine)
        return C.fail(problem) if problem else C.ok(state=state_of(sc, mine), rounds=mine)
    return _member_step(me, sc, change, client_day)


@tables.in_transaction
def _member_step(me, sc, change, client_day):
    from . import Learning
    run = _open_run(me, sc["id"])
    mine = clean_rounds(sc, run["rounds"] if run else [])
    rated = sum(1 for r in mine if r["ticks"] is not None)
    problem = change(sc, mine)
    if problem:
        return C.fail(problem)
    st = state_of(sc, mine)
    fields: dict = {"rounds": mine, "updated": C.now()}
    if st["done"]:
        fields.update(finished=C.now(), votes=st["ending"]["for"], ending=st["ending"]["key"])
    if run is None:
        row: dict = dict(finished=None, votes=None, ending=None)
        row.update(fields)
        app_tables.boardroom_runs.add_row(user=me, scenario=sc["id"], started=C.now(), is_demo=False, **row)
    else:
        run.update(**fields)
    if sum(1 for r in mine if r["ticks"] is not None) > rated:
        Learning.add_xp(me, ROUND_XP + (FINISH_XP if st["done"] else 0), Learning.today(client_day))
    return C.ok(state=st)


@anvil.server.callable
def boardroom_write(scenario_id, text, rounds=None):
    """Commit the answer to the current round. It can't be changed after this, and only now do the six points come back."""
    def change(sc, mine):
        t = C.text(text, MAX_TEXT, multiline=True)
        if len(t) < MIN_TEXT:
            return "Write a little more first: at least %d characters." % MIN_TEXT
        if mine and mine[-1]["ticks"] is None:
            return "This round's answer is already committed. Rate it to go on."
        if len(mine) >= len(sc["rounds"]):
            return "This one is finished. Start again to play it differently."
        mine.append({"r": sc["rounds"][len(mine)]["id"], "text": t, "ticks": None})
        return None
    return _step(scenario_id, rounds, change)


@anvil.server.callable
def boardroom_rate(scenario_id, ticks, rounds=None, client_day=None):
    """The member's own rating of the committed answer: which of the six points it really contained."""
    def change(sc, mine):
        if not mine or mine[-1]["ticks"] is not None:
            return "Write and commit your answer first."
        rd = sc["rounds"][len(mine) - 1]
        want = ticks if isinstance(ticks, (list, tuple)) else []
        mine[-1]["ticks"] = [m[0] for m in rd["moves"] if m[0] in want]
        return None
    return _step(scenario_id, rounds, change, client_day)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def boardroom_again(scenario_id):
    """Start a fresh run. A finished run stays in the history; an unfinished one is dropped."""
    me = C.require_user()
    sc = _scenario(scenario_id)
    if sc is None:
        return C.fail("That scenario doesn't exist.")
    why = may_open(sc, me)
    if why:
        return _refuse(sc, why)
    run = _open_run(me, sc["id"])
    if run is not None:
        run.delete()
    app_tables.boardroom_runs.add_row(user=me, scenario=sc["id"], rounds=[], started=C.now(), updated=C.now(), finished=None, votes=None,
                                      ending=None, is_demo=False)
    return C.ok(state=state_of(sc, []))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def boardroom_keep(scenario_id, rounds):
    """After signing up: keep the rounds a visitor played in this browser. Never replaces a run the member already has."""
    me = C.require_user()
    sc = _scenario(scenario_id)
    if sc is None or may_open(sc, me):
        return C.fail("That scenario can't be saved.")
    mine = clean_rounds(sc, rounds)
    if not mine:
        return C.fail("There is nothing to save yet.")
    if _last_run(me, sc["id"]) is not None:
        return C.ok(saved=False)
    st = state_of(sc, mine)
    app_tables.boardroom_runs.add_row(user=me, scenario=sc["id"], rounds=mine, started=C.now(), updated=C.now(), is_demo=False,
                                      finished=C.now() if st["done"] else None, votes=st["ending"]["for"] if st["done"] else None,
                                      ending=st["ending"]["key"] if st["done"] else None)
    return C.ok(saved=True)


def dashboard_card(user):
    """Home: the run to go on with (or the next scenario to try) and where its six seats stand."""
    mine = summary(user)
    open_ = [s for s in SCENARIOS if (mine.get(s["id"]) or {}).get("status") == "open" and not may_open(s, user)]
    fresh = [s for s in SCENARIOS if s["id"] not in mine and not may_open(s, user)]
    sc = (open_ or fresh or [None])[0]
    if sc is None:
        done = [s for s in SCENARIOS if s["id"] in mine]
        if not done:
            return None
        sc = min(done, key=lambda s: (mine[s["id"]]["best"] or 0))
    run = _open_run(user, sc["id"]) or _last_run(user, sc["id"])
    st = state_of(sc, clean_rounds(sc, run["rounds"] if run else []))
    return {"id": sc["id"], "title": sc["title"], "company": sc["company"], "you": sc["you"], "rounds": len(sc["rounds"]),
            "status": (mine.get(sc["id"]) or {}).get("status") or "new", "round": st["round"]["n"] if st["round"] else len(sc["rounds"]),
            "when": st["round"]["when"] if st["round"] else "", "round_title": st["round"]["title"] if st["round"] else "",
            "ending": st["ending"]["title"] if st["ending"] else None, "votes": st["ending"]["for"] if st["ending"] else None,
            "seats": st["seats"], "finished": sum(1 for v in mine.values() if v["times"]), "all": len(SCENARIOS)}
