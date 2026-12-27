"""A named executive reviewer (2026-12-27). THERE IS NONE YET, and visitors must never see a hint of one until a real person agreed.

The owner enters a real person here (Admin, tab Reviewer): name, role, an https link that proves who they are, and the date they agreed.
A comment is shown on a page only when the person is ticked as agreed AND switched on AND the comment itself is switched on.
Comments belong to a Casebook case (shown with the story) or to a challenge (shown only with the model answer, so it can't give the answer away).
Never add an example person, a placeholder name or a sample quote: not in demo data, not in tests that reach a screen.
brief(): a one-page letter the owner can send to somebody, as a page to print or a Word file.
Tables: experts, expert_comments.
"""
import datetime as dt

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import Curriculum as K
from . import Files
from . import common as C

LINK_MAX = 300


def _on(x):
    return bool(x is not None and x["agreed"] is True and x["live"] is True and x["agreed_on"] is not None)


def comments_for(kind, ref):
    """What visitors may read about one case: [] until somebody real agreed."""
    return [{"name": r["expert"]["name"], "role": r["expert"]["role"], "link": r["expert"]["link"], "text": r["text"], "day": C.iso(r["day"])}
            for r in app_tables.expert_comments.search(kind=kind, ref=ref, live=True) if _on(r["expert"])]


def _ref_name(kind, ref):
    if kind == "case":
        return K.CASE_BY_ID[ref]["title"] if ref in K.CASE_BY_ID else ""
    return K.CHALLENGES[ref]["title"] if ref in K.CHALLENGES else ""


def _view(x):
    return {"id": x.get_id(), "name": x["name"], "role": x["role"], "link": x["link"], "agreed": bool(x["agreed"]), "agreed_on": C.iso(x["agreed_on"]), "live": bool(x["live"]), "shown": _on(x),
            "comments": [{"id": r.get_id(), "kind": r["kind"], "ref": r["ref"], "about": _ref_name(r["kind"], r["ref"]), "text": r["text"], "day": C.iso(r["day"]), "live": bool(r["live"])}
                         for r in app_tables.expert_comments.search(tables.order_by("created", ascending=False), expert=x)]}


@anvil.server.callable(require_user=True)
def admin_experts():
    C.require_admin()
    refs = [{"key": "case:" + str(c["id"]), "name": "Casebook: " + str(c["title"])} for c in K.CASES] + \
           [{"key": "challenge:" + cid, "name": "Challenge: " + K.CHALLENGES[cid]["title"]} for cid in K.CALL_ROTATION]
    return C.ok(items=[_view(x) for x in app_tables.experts.search(tables.order_by("created", ascending=True))], refs=refs)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def admin_expert_save(expert_id, name, role, link, agreed, agreed_on, live):
    C.require_admin()
    name, role, link = C.text(name, 80), C.text(role, 120), C.text(link, LINK_MAX)
    if len(name) < 3 or len(role) < 3:
        return C.fail("Type the person's real name and role.")
    if not link.lower().startswith("https://") or " " in link or "." not in link[8:]:
        return C.fail("Add a link that starts with https:// and shows who this person is.")
    day = C.day(agreed_on, dt.date(2020, 1, 1), C.now().date() + dt.timedelta(days=1))
    if agreed is True and day is None:
        return C.fail("Type the date on which this person agreed.")
    if live and agreed is not True:
        return C.fail("Nobody is shown before they agreed. Tick it only when you have their yes in writing.")
    values = {"name": name, "role": role, "link": link, "agreed": agreed is True, "agreed_on": day, "live": bool(live)}
    x = C.row_by_id(app_tables.experts, expert_id) if expert_id else None
    if expert_id and x is None:
        return C.fail("That person isn't in the list any more.")
    if x is None:
        x = app_tables.experts.add_row(created=C.now(), track="", **values)
    else:
        x.update(**values)
    return C.ok(item=_view(x))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def admin_expert_delete(expert_id):
    """The person and all their comments."""
    C.require_admin()
    x = C.row_by_id(app_tables.experts, expert_id)
    if x is not None:
        for r in list(app_tables.expert_comments.search(expert=x)):
            r.delete()
        x.delete()
    return C.ok()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def admin_expert_comment(expert_id, comment_id, about, text, day, live):
    """Add or change a comment. about = "case:<id>" or "challenge:<id>"."""
    C.require_admin()
    x = C.row_by_id(app_tables.experts, expert_id)
    kind, _sep, ref = str(about or "").partition(":")
    if x is None:
        return C.fail("That person isn't in the list any more.")
    if kind not in ("case", "challenge") or not _ref_name(kind, ref):
        return C.fail("Pick the case this comment is about.")
    text = C.text(text, 1500, multiline=True)
    if len(text) < 20:
        return C.fail("Paste the comment in the person's own words (20 characters or more).")
    on = C.day(day, dt.date(2020, 1, 1), C.now().date() + dt.timedelta(days=1)) or C.now().date()
    r = C.row_by_id(app_tables.expert_comments, comment_id) if comment_id else None
    if r is not None and r["expert"] == x:
        r.update(kind=kind, ref=ref, text=text, day=on, live=bool(live))
    elif comment_id:
        return C.fail("That comment doesn't exist any more.")
    else:
        app_tables.expert_comments.add_row(expert=x, kind=kind, ref=ref, text=text, day=on, live=bool(live), created=C.now())
    return C.ok(item=_view(x))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def admin_expert_uncomment(comment_id):
    C.require_admin()
    r = C.row_by_id(app_tables.expert_comments, comment_id)
    if r is not None:
        r.delete()
    return C.ok()


def brief():
    """The one-page letter. Facts about the app come from the app itself; nothing about the reader is assumed."""
    return {"title": "Would you comment on three business cases?",
            "intro": "C-Suite Coach is a website where people who lead, or soon will, practise decisions in writing. They read a real or invented case, write what they would do, and only then see how others handled it. "
                     "It has %d programs, %d cases from business history and %d written challenges. It is self-taught: nobody grades the answers, and its certificates are not accredited." % (len(K.TRACKS), len(K.CASES), len(K.CALL_ROTATION)),
            "why": "What is missing is somebody who has sat in the chair. I would like one person with real executive experience to say, under their own name, where our model answers are right and where life is different.",
            "ask_title": "What I ask", "asks": ["Read three cases of your choice. Each takes about ten minutes.", "Write a short comment on each, 80 to 200 words, in your own words. Say so when you disagree with our answer.",
                                                "Tell me how your name and role should be written, and one link that shows who you are."],
            "get_title": "What you can count on", "gets": ["Nothing appears before you have seen it on the page and said yes in writing.", "Your words are not changed. If a comment must be shorter, you shorten it.",
                                                           "You can ask me to take everything down at any time, without a reason.", "Your name is not used in advertising, and I don't say that you endorse the app.",
                                                           "Your comment stands next to one case. You are not responsible for the rest."],
            "pay": "Payment or thanks: to be agreed between us. (Write your offer here before you send this.)",
            "yes": "If you say yes, reply with: the three cases, your name and role as they should appear, your link, and the sentence \"You may show my comments on C-Suite Coach until I ask you to remove them.\"",
            "cases": [{"title": c["title"], "company": c["company"], "year": c["year"]} for c in K.CASES[:6]]}


@anvil.server.callable(require_user=True)
def admin_brief(as_file=False):
    C.require_admin()
    b = brief()
    if not as_file:
        return C.ok(brief=b, link=(anvil.server.get_app_origin() or "").rstrip("/"))
    blocks = [("title", b["title"]), ("p", b["intro"]), ("p", b["why"]), ("h", b["ask_title"])] + [("li", a) for a in b["asks"]] + [("h", b["get_title"])] + [("li", g) for g in b["gets"]] + \
             [("h", "Six cases to start from")] + [("li", "%s (%s, %s)" % (c["title"], c["company"], c["year"])) for c in b["cases"]] + [("p", b["pay"]), ("p", b["yes"])]
    return C.ok(file=Files.docx("Brief for an executive reviewer", blocks))
