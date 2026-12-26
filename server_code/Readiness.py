"""The readiness profile (2026-12-26): what a member has practised in eight areas of the job, by the kind of evidence.

It counts what is already saved: drills learned, module challenges, boardroom rounds and marks other people gave on a
second opinion. It never turns them into one score, and it says plainly that it does not predict a job. Every module
belongs to exactly one area (test_server.py checks that).

Levels, from the evidence and not from an average:
    none       nothing yet
    recall     drills learned, no decision written
    applied    a challenge passed, or half of the sound points in its boardroom rounds
    confirmed  someone else marked an answer in this area at 70% or more
"""
import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Curriculum as K

AREAS: list = [
    ("decisions", "Deciding and setting direction", ["core-decide", "core-direction", "ceo-first100", "coo-role"]),
    ("board", "Working with a board", ["core-board", "exe-boardpaper", "bmd-ma-deal", "bmd-activism"]),
    ("crisis", "Leading in a crisis", ["core-crisis", "coo-resilience", "tech-cyber", "exe-crisiscomms"]),
    ("capital", "Money and capital", ["ceo-capital", "cfo-faces", "cfo-risk", "cfo-investors", "fin-statements", "fin-cash", "fin-unit", "fin-invest"]),
    ("people", "People and hiring", ["core-leaders", "chro-partner", "chro-culture", "chro-succession", "hir-method", "hir-product", "hir-marketing",
                                     "hir-operations", "hir-project"]),
    ("execution", "Execution and change", ["ceo-transform", "coo-rhythm", "exe-okrs", "exe-change", "bmd-ma-integrate"]),
    ("technology", "Technology and AI", ["tech-debt", "tech-change", "bmd-ai-board", "bmd-ai-run"]),
    ("influence", "Customers, partners and influence", ["core-stakeholders", "cmo-mandate", "cmo-brand", "cmo-pricing", "exe-negotiate"]),
]
AREA_OF = {m: a[0] for a in AREAS for m in a[2]}
LEVELS = {"none": "No evidence yet", "recall": "You know it", "applied": "You have used it", "confirmed": "Someone else agrees"}


def _boardroom(user):
    """{area: [sound points made, sound points possible]} from each scenario's latest run."""
    from . import Boardroom as B
    out: dict = {}
    try:
        for sc in B.SCENARIOS:
            run = B._open_run(user, sc["id"]) or B._last_run(user, sc["id"])
            if run is None:
                continue
            for r in B.play(sc, B.clean_rounds(sc, run["rounds"]))["past"]:
                o = out.setdefault(AREA_OF[r["study"]["id"]], [0, 0])
                o[0] += r["good_done"]
                o[1] += r["good_all"]
    except AttributeError as e:   # boardroom_runs is missing until the Schema Mismatch is accepted
        print("readiness: %r" % (e,))
    return out


def _second(user):
    out: dict = {}
    for r in app_tables.reviews.search(owner=user, revoked=False):
        ch = K.CHALLENGES.get(r["challenge"] or "")
        if r["reviewed"] is not None and ch and ch.get("module"):
            out.setdefault(AREA_OF[ch["module"]], []).append(int(r["score"] or 0))
    return out


def profile(user):
    states, prog = K.user_states(user), K.user_progress(user)
    board, second = _boardroom(user), _second(user)
    items: list = []
    for key, title, mods in AREAS:
        st = {m: K.module_status(m, states, prog) for m in mods}
        learned, total = sum(s["learned"] for s in st.values()), sum(s["total"] for s in st.values())
        tried = [s["challenge"] for s in st.values() if s["challenge"]]
        passed = sum(1 for s in st.values() if s["challenge_passed"])
        b, marks = board.get(key, [0, 0]), second.get(key, [])
        level = ("confirmed" if any(x >= K.PASS_CHALLENGE for x in marks) else
                 "applied" if passed or (b[1] and b[0] * 2 >= b[1]) else "recall" if learned else "none")
        facts = []
        if learned:
            facts.append("%d of %d drills learned" % (learned, total))
        if tried:
            facts.append("%d of %d challenges passed" % (passed, len(mods)))
        if b[1]:
            facts.append("%d of %d sound points in the boardroom" % (b[0], b[1]))
        if marks:
            facts.append("marked by someone else: %d%%" % round(sum(marks) / float(len(marks))))
        nxt = next((m for m in mods if not st[m]["complete"]), mods[0])
        items.append({"key": key, "title": title, "level": level, "facts": facts, "modules": len(mods),
                      "level_text": "Practised, not shown yet" if level == "none" and facts else LEVELS[level],
                      "done": sum(1 for s in st.values() if s["complete"]), "next": {"id": nxt, "title": K.MODULES[nxt]["title"]}})
    order = ["none", "recall", "applied", "confirmed"]
    counts = {k: sum(1 for i in items if i["level"] == k) for k in order}
    thin = min(items, key=lambda i: order.index(i["level"]))
    return {"items": items, "counts": counts, "thin": thin["key"] if thin["level"] != "confirmed" else None}


@anvil.server.callable(require_user=True)
def readiness_profile():
    return C.ok(**profile(C.require_user()))
