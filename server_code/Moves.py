"""Monday moves (2026-12-26): one thing a member says they will do at work, asked about a week later.

A move comes from a module's Do list, from something their boardroom answer left out, or in their own words. After
DAYS days Home asks once how it went: done, partly or not, with an optional private note. Nobody else sees moves: not a
team manager, not a reviewer (Teams.py and Reviews.py never read this table).

Table monday_moves: user, text, label (where it came from), link (#page), created, due (date), outcome, note, closed, is_demo.
"""
import datetime as dt

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import common as C

DAYS = 7
MAX_OPEN = 3
OUTCOMES = ("done", "partly", "not")
SAFE_PAGES = ("#module/", "#boardroom", "#cases/", "#ninety")


def _view(r, day):
    return {"id": r.get_id(), "text": r["text"] or "", "label": r["label"] or "", "link": r["link"] or "", "created": C.iso(r["created"]),
            "due": C.iso(r["due"]), "ask": r["outcome"] is None and r["due"] is not None and r["due"] <= day,
            "days_left": max(0, (r["due"] - day).days) if r["due"] is not None else 0,
            "outcome": r["outcome"], "note": r["note"] or "", "closed": C.iso(r["closed"])}


def _day(client_day):
    from .Learning import today
    return today(client_day)


def for_user(user, day):
    rows = list(app_tables.monday_moves.search(tables.order_by("created", ascending=False), user=user))
    open_ = sorted([r for r in rows if r["outcome"] is None], key=lambda r: r["due"] or day)
    done = [r for r in rows if r["outcome"] is not None]
    return {"open": [_view(r, day) for r in open_], "past": [_view(r, day) for r in done[:20]],
            "kept": sum(1 for r in done if r["outcome"] == "done"), "closed": len(done), "max_open": MAX_OPEN}


@anvil.server.callable(require_user=True)
def my_moves(client_day=None):
    return C.ok(**for_user(C.require_user(), _day(client_day)))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def add_move(text, label="", link="", client_day=None):
    me = C.require_user()
    day = _day(client_day)
    text = C.text(text, 300)
    if len(text) < 8:
        return C.fail("Say what you will do, in a few words.")
    rows = [r for r in app_tables.monday_moves.search(user=me, outcome=None)]
    if any((r["text"] or "") == text for r in rows):
        return C.fail("You already have that move open.")
    if len(rows) >= MAX_OPEN:
        return C.fail("You have %d moves open. Finish or remove one on your home page first." % MAX_OPEN)
    if C.rate_limited("move", 30, 3600):
        return C.fail("That's a lot of moves in one hour. Do one of them first.")
    link = str(link or "")
    r = app_tables.monday_moves.add_row(user=me, text=text, label=C.text(label, 120), link=link[:120] if link.startswith(SAFE_PAGES) else "",
                                        created=C.now(), due=day + dt.timedelta(days=DAYS), outcome=None, note="", closed=None, is_demo=False)
    return C.ok(move=_view(r, day))


def _mine(move_id):
    me = C.require_user()
    r = C.row_by_id(app_tables.monday_moves, move_id)
    return r if r is not None and r["user"] == me else None


@anvil.server.callable(require_user=True)
@tables.in_transaction
def close_move(move_id, outcome, note="", client_day=None):
    r = _mine(move_id)
    if r is None:
        return C.fail("That move isn't yours.")
    if outcome not in OUTCOMES:
        return C.fail("Pick done, partly or not.")
    r.update(outcome=outcome, note=C.text(note, 1000, multiline=True), closed=C.now())
    return C.ok(**for_user(C.require_user(), _day(client_day)))


@anvil.server.callable(require_user=True)
def remove_move(move_id, client_day=None):
    r = _mine(move_id)
    if r is None:
        return C.fail("That move isn't yours.")
    r.delete()
    return C.ok(**for_user(C.require_user(), _day(client_day)))
