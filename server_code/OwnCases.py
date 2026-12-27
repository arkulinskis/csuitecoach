"""Bring my own case (2026-12-27): a member turns a situation from their own work into a structured case. PRIVATE.

Names and companies are found and replaced in the BROWSER (client_code/masking.py) before anything is sent: what arrives here is the
masked text, and the original is never stored. The member confirms the result (checked=True). As a second line the server refuses text
that still holds an email address, a phone number or a web link.
Who can read one: the member, and one coach if the member shares it (own_cases.shared -> coach_clients), live until they take it back.
No admin page shows them. Deleting is final: the row goes, and so do the defences written about it (hostile_runs).
Two windows: a save says which version it started from (rev). If the stored one is newer, the save becomes a second case, so nothing is lost.
"""
import re

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import Curriculum as K
from . import common as C

LIMITS = {"situation": 4000, "decision": 600, "by": 100, "people": 1000, "options": 1500, "unknown": 1000, "answer": 4000, "against": 1000}
TITLE_MAX, MAX_CASES = 80, 30
# kind: name, questions to answer honestly, modules that help, a Casebook case to read next to it
KINDS: dict = {
    "people": {"name": "A person or a team", "ask": ["What have I seen myself, and what was I told?", "Has this person heard it from me, in plain words?", "What did I do that made it worse?"],
               "study": ["core-leaders", "exe-change"]},
    "money": {"name": "Money", "ask": ["Which figure do I rely on most, and who worked it out?", "What happens if it is a third worse?", "What would I do with the money otherwise?"],
              "study": ["fin-invest", "fin-cash"]},
    "customer": {"name": "A customer or a supplier", "ask": ["What do they want that they haven't said?", "What do I do if they say no?", "Would I agree to this if they were my smallest customer?"],
                 "study": ["exe-negotiate", "core-stakeholders"]},
    "crisis": {"name": "Something went wrong", "ask": ["What do I know for certain, and since when?", "Who could be hurt while I wait?", "What will I wish I had said today?"],
               "study": ["core-crisis", "exe-crisiscomms"]},
    "change": {"name": "A change people don't want", "ask": ["Who loses something, and have I said so?", "What stays the same?", "Which part could I let them decide?"],
               "study": ["exe-change", "core-stakeholders"]},
    "board": {"name": "My board or my boss", "ask": ["What will surprise them, and who tells them before the meeting?", "What exactly do I ask them to decide?", "Which question do I hope they won't ask?"],
              "study": ["core-board", "exe-boardpaper"]},
    "other": {"name": "Something else", "ask": ["Can I undo it later? If yes, why am I still waiting?", "What would I tell a friend in my place?", "What would change my mind?"],
              "study": ["core-decide", "core-direction"]},
}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.\w{2,}")
LINK = re.compile(r"\b(https?://|www\.)\S+", re.IGNORECASE)
PHONE = re.compile(r"(?<![\w.,])\+?\(?\d{1,4}\)?(?:[\s./-]\(?\d{2,4}\)?){2,5}(?![\w%])")
YEARS = re.compile(r"^(?:(?:19|20)\d\d\D+)*(?:19|20)\d\d$")


def contact_left(texts):
    """The first thing in the text that points at a real person or company, or ""."""
    for t in texts:
        for rx in (EMAIL, LINK):
            m = rx.search(t or "")
            if m:
                return m.group(0)
        for m in PHONE.finditer(t or ""):
            if len(re.sub(r"\D", "", m.group(0))) >= 9 and not YEARS.match(m.group(0).strip()):
                return m.group(0)
    return ""


def _kind(key):
    return key if isinstance(key, str) and key in KINDS else "other"


def help_for(kind):
    k = KINDS[_kind(kind)]
    mods = [K.MODULES[m] for m in k["study"]]
    cases = [c for m in mods for c in m["cases"] if c in K.CASE_BY_ID]
    return {"ask": list(k["ask"]), "study": [{"id": m["id"], "title": m["title"]} for m in mods],
            "cases": [{"id": c, "title": K.CASE_BY_ID[c]["title"]} for c in list(dict.fromkeys(cases))[:2]]}


def structured(r):
    """The case as its owner and a coach it is shared with read it."""
    b = r["body"] or {}
    marks = r["marks"] or []
    return dict({k: str(b.get(k) or "") for k in LIMITS}, id=r.get_id(), title=r["title"] or "My case", kind=_kind(r["kind"]), kind_name=KINDS[_kind(r["kind"])]["name"],
                rev=int(r["rev"] or 0), updated=C.iso(r["updated"]), marks=[bool(marks[i]) if i < len(marks) else False for i in range(3)], **help_for(r["kind"]))


def _mine(user, case_id):
    r = C.row_by_id(app_tables.own_cases, case_id)
    return r if r is not None and r["user"] == user else None


def _coaches(user):
    """The coaches this member works with now: [{link row id, name}]."""
    from . import Coach
    return Coach.my_coaches(user)


def _shared(r):
    link = r["shared"]
    return link.get_id() if link is not None and link["status"] == "active" else None


@anvil.server.callable(require_user=True)
def own_list():
    me = C.require_user()
    rows = list(app_tables.own_cases.search(tables.order_by("updated", ascending=False), user=me))
    return C.ok(items=[{"id": r.get_id(), "title": r["title"] or "My case", "kind_name": KINDS[_kind(r["kind"])]["name"], "updated": C.iso(r["updated"]),
                        "answered": bool(str((r["body"] or {}).get("answer") or "").strip()), "shared": _shared(r) is not None} for r in rows],
                kinds=[{"key": k, "name": v["name"]} for k, v in KINDS.items()], limits=dict(LIMITS, title=TITLE_MAX), most=MAX_CASES)


@anvil.server.callable(require_user=True)
def own_get(case_id):
    me = C.require_user()
    r = _mine(me, case_id)
    if r is None:
        return C.fail("That case doesn't exist, or it isn't yours.")
    return C.ok(case=structured(r), shared=_shared(r), coaches=_coaches(me))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def own_save(case_id, title, kind, body, rev=0, checked=False):
    """Create (case_id None) or save. Returns copied=True when another window had saved a newer version: this one is then kept as its own case."""
    me = C.require_user()
    if checked is not True:
        return C.fail("Read the text once more and tick that no real name, company or secret is left in it.")
    b = C.fields(body, LIMITS)
    title = C.text(title, TITLE_MAX)
    if len(b["situation"]) < 40:
        return C.fail("Describe the situation in a few sentences first (40 characters).")
    left = contact_left([title] + list(b.values()))
    if left:
        return C.fail("“%s” points at a real person or company. Replace it and save again." % left[:60])
    me["last_seen"] = C.now()
    r = _mine(me, case_id) if case_id else None
    if case_id and r is None:
        return C.fail("That case doesn't exist any more. Copy your text before you leave this page.")
    copied = False
    if r is not None and int(r["rev"] or 0) != C.whole(rev, 0, 10 ** 6, -1):
        r, copied = None, True
        title = C.text((title or "My case")[:TITLE_MAX - 14] + " (second copy)", TITLE_MAX)
    if r is None:
        if len(app_tables.own_cases.search(user=me)) >= MAX_CASES and not copied:
            return C.fail("You have %d cases already. Delete one you no longer need." % MAX_CASES)
        r = app_tables.own_cases.add_row(user=me, title=title or "My case", kind=_kind(kind), body=b, marks=[], rev=1, shared=None, created=C.now(), updated=C.now())
    else:
        r.update(title=title or "My case", kind=_kind(kind), body=b, rev=int(r["rev"] or 0) + 1, updated=C.now())
    return C.ok(case=structured(r), copied=copied, shared=_shared(r))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def own_mark(case_id, index, done):
    """Tick one of the three questions the member answered honestly."""
    me = C.require_user()
    r = _mine(me, case_id)
    i = C.whole(index, -1, 3, -1)
    if r is None or i not in (0, 1, 2):
        return C.fail("That case doesn't exist, or it isn't yours.")
    marks = [bool(m) for m in (r["marks"] or [])][:3]
    marks += [False] * (3 - len(marks))
    marks[i] = bool(done)
    r["marks"] = marks
    return C.ok(marks=marks)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def own_share(case_id, link_id):
    """Show one case to one coach the member works with, or to nobody (link_id None)."""
    me = C.require_user()
    r = _mine(me, case_id)
    if r is None:
        return C.fail("That case doesn't exist, or it isn't yours.")
    if not link_id:
        r["shared"] = None
        return C.ok(shared=None)
    link = C.row_by_id(app_tables.coach_clients, link_id)
    if link is None or link["client"] != me or link["status"] != "active":
        return C.fail("You are not working with that coach.")
    r["shared"] = link
    return C.ok(shared=link.get_id())


@anvil.server.callable(require_user=True)
@tables.in_transaction
def own_delete(case_id):
    """Gone for good: the case and every defence written about it."""
    me = C.require_user()
    r = _mine(me, case_id)
    if r is None:
        return C.fail("That case doesn't exist, or it isn't yours.")
    for run in list(app_tables.hostile_runs.search(user=me, decision="own:" + r.get_id())):
        run.delete()
    r.delete()
    return C.ok()
