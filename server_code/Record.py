"""Skill record without hype (2026-12-27): one page that shows what a member really did here. CLOSED until they open it themselves.

What is on it: certificates (self-issued by this app, and the page says so in the first line), programs in progress, cases written with the
member's OWN marks labelled as their own, and marks given by other people. A reviewer's name and comment appear only when that reviewer
ticked "may show" on the review form (reviews.may_show); without the tick the review is only counted. No score, no rank, no badge.
#record/<token>: a new link makes the old one useless; closing makes the page "not found" for everybody but the member.
Table skill_records: user, token, open, show {certs, cases, notes}, created, opened.
"""
import secrets as _secrets

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import Credentials
from . import Curriculum as K
from . import common as C

PARTS = ("certs", "cases", "notes")


def _show(r):
    s = r["show"] if r is not None and isinstance(r["show"], dict) else {}
    return {k: s.get(k) is not False for k in PARTS}


def build(user, show):
    """The record itself: only counts and titles from the member's own rows, never the text of an answer."""
    out: dict = {"name": C.name_of(user), "since": C.iso(user["signed_up"]), "certs": [], "programs": [], "cases": [], "notes": [], "others": 0, "case_count": 0, "boards": 0, "defended": 0, "numbers": 0}
    if show["certs"]:
        out["certs"] = [{"title": K.credential_name(r["track"]), "code": r["code"], "issued": C.iso(r["issued"])}
                        for r in sorted(app_tables.credentials.search(user=user, revoked=False), key=lambda r: C.aware(r["issued"]))]
        prog = K.user_progress(user)
        for t in K.TRACKS:
            done = sum(1 for m in t["modules"] if prog.get(m) is not None and prog[m]["completed_at"])
            if done:
                out["programs"].append({"title": t["title"], "done": done, "all": len(t["modules"])})
    if show["cases"]:
        best: dict = {}
        for a in app_tables.attempts.search(user=user):
            if a["challenge"] in K.CHALLENGES:
                b = best.setdefault(a["challenge"], {"title": K.CHALLENGES[a["challenge"]]["title"], "own": 0, "tries": 0})
                b["own"], b["tries"] = max(b["own"], int(a["score"] or 0)), b["tries"] + 1
        out["cases"] = sorted(best.values(), key=lambda b: b["title"])
        out["case_count"] = len(best)
        out["boards"] = len(set(r["scenario"] for r in app_tables.boardroom_runs.search(user=user) if r["finished"] is not None))
        out["defended"] = len(set(r["decision"] for r in app_tables.hostile_runs.search(user=user) if r["finished"] is not None and not str(r["decision"]).startswith("own:")))
        out["numbers"] = len(set(r["drill"] for r in app_tables.number_runs.search(user=user)))
    if show["notes"]:
        for r in sorted(app_tables.reviews.search(owner=user, revoked=False), key=lambda r: C.aware(r["created"]), reverse=True):
            if r["reviewed"] is None or r["challenge"] not in K.CHALLENGES:
                continue
            if r["may_show"] is True:
                out["notes"].append({"by": r["reviewer"] or "A reviewer", "case": K.CHALLENGES[r["challenge"]]["title"], "mark": int(r["score"] or 0), "text": r["comment"] or "", "day": C.iso(r["reviewed"])})
            else:
                out["others"] += 1
    return out


def _mine(user):
    return app_tables.skill_records.get(user=user)


@anvil.server.callable(require_user=True)
def my_record():
    me = C.require_user()
    r = _mine(me)
    show = _show(r)
    return C.ok(open=bool(r is not None and r["open"]), token=r["token"] if r is not None else None, show=show, record=build(me, show), named=bool(me["display_name"]))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def record_set(open_=None, show=None, new_link=False):
    """Open or close the page, pick its parts, or make a new link."""
    me = C.require_user()
    me["last_seen"] = C.now()
    r = _mine(me)
    if r is None:
        r = app_tables.skill_records.add_row(user=me, token=_secrets.token_urlsafe(12), open=False, show={}, created=C.now(), opened=None)
    if show is not None:
        given = show if isinstance(show, dict) else {}
        r["show"] = {k: bool(given.get(k, _show(r)[k])) for k in PARTS}
    if new_link:
        r["token"] = _secrets.token_urlsafe(12)
    if open_ is not None:
        if open_ and not me["display_name"]:
            return C.fail("Type your name on your profile first: it goes on top of the record.")
        r["open"] = bool(open_)
        if open_:
            r["opened"] = C.now()
    return C.ok(open=bool(r["open"]), token=r["token"], show=_show(r))


@anvil.server.callable
def get_record(token):
    """Public, but only while its owner has it open."""
    if not isinstance(token, str) or not 8 <= len(token) <= 64:
        return C.ok(found=False)
    r = app_tables.skill_records.get(token=token)
    me = C.me()
    if r is None or r["user"] is None or r["user"]["enabled"] is False or (not r["open"] and r["user"] != me):
        return C.ok(found=False)
    return C.ok(found=True, open=bool(r["open"]), mine=r["user"] == me, record=build(r["user"], _show(r)))
