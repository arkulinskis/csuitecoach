"""Monday decision (2026-12-27): one five-minute case a week, and what other people chose.

The case is the weekly Boardroom Call (Curriculum.call_for). After a member's answer is saved, the Challenge page asks which of three
short courses of action is closest to it (content_choices.py). What others chose is shown ONLY from real members' own choices, and only
once at least MINIMUM of them answered that case; before that the page says how many there are. Demo accounts never count.

NO EMAIL IS SENT. Members can tick "tell me when a new case is open" (users.monday_optin, off by default); the page says that nothing goes
out yet, and the admin page shows how many ticked it plus a preview of the text. The reminder that works today is a calendar file.
Table call_choices: user, challenge, week, choice (0-2), created, is_demo.
"""
import datetime as dt

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import Curriculum as K
from . import Files
from . import common as C
from .content_choices import CHOICES

MINIMUM = 10


def tally(challenge_id):
    """{n, minimum, counts}: counts only from MINIMUM people on. One person counts once, with their latest choice."""
    latest = {}
    for r in app_tables.call_choices.search(tables.order_by("created", ascending=True), challenge=challenge_id, is_demo=False):
        u, c = r["user"], r["choice"]
        if u is not None and not u["is_demo"] and c is not None and 0 <= int(c) < 3:
            latest[u.get_id()] = int(c)
    n = len(latest)
    counts = [sum(1 for v in latest.values() if v == i) for i in range(3)] if n >= MINIMUM else None
    return {"n": n, "minimum": MINIMUM, "counts": counts}


def _mine(user, challenge_id, week=None):
    want = {"user": user, "challenge": challenge_id}
    if week is not None:
        want["week"] = week
    for r in app_tables.call_choices.search(tables.order_by("created", ascending=False), **want):
        return r
    return None


def _answered(user, challenge_id):
    for _r in app_tables.attempts.search(user=user, challenge=challenge_id):
        return True
    return False


def _view(user, challenge_id):
    mine = _mine(user, challenge_id)
    chosen = int(mine["choice"]) if mine is not None and mine["choice"] is not None else None
    out = {"options": list(CHOICES[challenge_id]), "mine": chosen, "tally": None, "optin": bool(user["monday_optin"])}
    if chosen is not None:
        out["tally"] = tally(challenge_id)
    return out


@anvil.server.callable(require_user=True)
def monday_choice(challenge_id):
    """The three courses of action, once the member has an answer of their own. The tally comes after their choice."""
    me = C.require_user()
    if not isinstance(challenge_id, str) or challenge_id not in CHOICES:
        return C.fail("There is nothing to choose here.")
    if not _answered(me, challenge_id):
        return C.ok(options=None)
    return C.ok(**_view(me, challenge_id))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def monday_choose(challenge_id, choice, client_day=None):
    me = C.require_user()
    if not isinstance(challenge_id, str) or challenge_id not in CHOICES or not _answered(me, challenge_id):
        return C.fail("Write your own answer first.")
    n = C.whole(choice, -1, 3, -1)
    if n not in (0, 1, 2):
        return C.fail("Pick one of the three.")
    week = K.week_start(K._day(client_day))
    me["last_seen"] = C.now()       # two clicks at the same moment can't leave two rows
    row = _mine(me, challenge_id, week)
    if row is None:
        app_tables.call_choices.add_row(user=me, challenge=challenge_id, week=week, choice=n, created=C.now(), is_demo=bool(me["is_demo"]))
    else:
        row.update(choice=n, created=C.now())
    return C.ok(**_view(me, challenge_id))


@anvil.server.callable(require_user=True)
def monday_optin(on):
    """Only a wish: nothing is sent. The page says so."""
    me = C.require_user()
    me["monday_optin"] = bool(on)
    return C.ok(optin=bool(me["monday_optin"]))


def letter(day):
    """The text a Monday message would have. A preview for the owner; nothing sends it."""
    c = K.call_summary(day)
    return {"subject": "This week's decision: " + c["title"],
            "lines": [c["teaser"], c["ask"], "Five minutes. Write your answer before you read anyone else's.",
                      "You get this because you switched it on in C-Suite Coach. One click switches it off."],
            "link": "#call", "week_of": c["week_of"]}


@anvil.server.callable(require_user=True)
def monday_preview(client_day=None):
    C.require_user()
    return C.ok(letter=letter(K._day(client_day)))


@anvil.server.callable(require_user=True)
def monday_calendar(client_day=None):
    """A weekly entry for the member's own calendar: every Monday, no email and no account link needed."""
    C.require_user()
    day = K._day(client_day)
    first = K.week_start(day)
    first = first if first >= day else first + dt.timedelta(days=7)
    base = (anvil.server.get_app_origin() or "").rstrip("/")
    return C.ok(file=Files.ics("Monday decision", [{"uid": "monday-decision", "day": first, "weekly": True, "title": "Monday decision: one case, five minutes",
                                                    "text": "This week's case is open: %s/#call" % base}]))


@anvil.server.callable(require_user=True)
def admin_monday(client_day=None):
    C.require_admin()
    day = K._day(client_day)
    cid = K.call_for(day)
    return C.ok(optin=len([u for u in app_tables.users.search(monday_optin=True) if not u["is_demo"] and u["enabled"] is not False]), letter=letter(day),
                now=dict(tally(cid), title=K.CHALLENGES[cid]["title"], options=list(CHOICES[cid])))
