"""Small peer groups (2026-12-27): up to five people from five different industries, one Casebook case a month.

  - Joining is by invitation link. Being matched with strangers happens only to people who ask for it (circle_wishes), and the page says
    first what the others will see: the name you type, your industry and your one line. Never an email address, never your answers elsewhere.
  - Others' takes on this month's case appear only after you posted your own.
  - Everything is said in front of the whole group. There are NO private messages, and none may be added.
  - Leaving deletes everything you wrote there. Any post can be reported; a report keeps a copy, and an admin hides the post or leaves it.
  - No members are ever made up: an empty seat is shown as an empty seat.
Tables: circles, circle_members (status active / left / removed), circle_posts (kind take / comment), circle_reports, circle_wishes.
"""
import datetime as dt
import secrets as _secrets

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import Curriculum as K
from . import common as C

SEATS, MAX_CIRCLES = 5, 3
TAKE_MIN, TAKE_MAX, COMMENT_MAX, COMMENTS_A_MONTH = 60, 3000, 1200, 30
INDUSTRIES = ["Banking and insurance", "Building and property", "Charity and non-profit", "Consulting and law", "Consumer goods", "Culture and media", "Education", "Energy and utilities", "Farming and food",
              "Government", "Health care", "Hotels, travel and events", "Manufacturing", "Pharma and life science", "Retail and e-commerce", "Software and technology", "Telecom",
              "Transport and logistics", "Something else"]
RULES = ["What is said here stays here. You may use an idea, not repeat who said it.",
         "No names of real employers, customers or colleagues, and nothing confidential.",
         "Say what you would do and why. Disagree with the idea, not with the person.",
         "No selling and no recruiting.",
         "Leave whenever you like. What you wrote goes with you."]
REPORT_REASONS = ("Unkind or insulting", "Confidential information", "Selling or recruiting", "Something else")


def month_of(day):
    return "%04d-%02d" % (day.year, day.month)


def case_for(circle, month):
    """The month's case: each group starts somewhere else in the Casebook and walks through it, one a month."""
    y, m = int(month[:4]), int(month[5:7])
    return K.CASES[(y * 12 + m + int(circle["offset"] or 0)) % len(K.CASES)]


def _members(circle):
    return sorted(app_tables.circle_members.search(circle=circle, status="active"), key=lambda r: C.aware(r["joined"]))


def _me_in(user, circle_id):
    """(circle, my active membership) or (None, None)."""
    c = C.row_by_id(app_tables.circles, circle_id)
    if c is None or c["closed"] is not None:
        return None, None
    m = app_tables.circle_members.search(circle=c, user=user, status="active")
    for row in m:
        return c, row
    return None, None


def _mine(user):
    return [m for m in app_tables.circle_members.search(user=user, status="active") if m["circle"] is not None and m["circle"]["closed"] is None]


def _card(name, industry, line, rules):
    """(problem or None, name, industry, line) for what a member shows the group."""
    name, line = C.text(name, 40), C.text(line, 140)
    if len(name) < 2 or "@" in name or "@" in line:
        return "Type the name the group will see. It can be a first name; leave email addresses out.", "", "", ""
    if not isinstance(industry, str) or industry not in INDUSTRIES:
        return "Pick your industry.", "", "", ""
    if rules is not True:
        return "Read the house rules and tick that you will keep them.", "", "", ""
    return None, name, industry, line


def _brief(m):
    c = m["circle"]
    members = _members(c)
    month = month_of(C.now().date())
    posted = any(True for _p in app_tables.circle_posts.search(circle=c, user=m["user"], month=month, kind="take"))
    return {"id": c.get_id(), "name": c["name"], "members": len(members), "seats": SEATS, "case": case_for(c, month)["title"], "posted": posted}


@anvil.server.callable(require_user=True)
def circle_home():
    me = C.require_user()
    if len(app_tables.circle_wishes.search()) >= SEATS:
        _match()          # two people who asked at the same moment may each have seen only four
    wish = app_tables.circle_wishes.get(user=me)
    return C.ok(items=[_brief(m) for m in _mine(me)], most=MAX_CIRCLES, seats=SEATS, industries=INDUSTRIES, rules=RULES, name=C.first_name(me) if me["display_name"] else "",
                wish={"name": wish["name"], "industry": wish["industry"], "line": wish["line"] or ""} if wish is not None else None)


def _add_member(circle, user, name, industry, line):
    return app_tables.circle_members.add_row(circle=circle, user=user, name=name, industry=industry, line=line, status="active", joined=C.now(), ended=None)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_create(title, name, industry, line, rules):
    me = C.require_user()
    title = C.text(title, 60)
    if len(title) < 3:
        return C.fail("Give the group a name.")
    problem, name, industry, line = _card(name, industry, line, rules)
    if problem:
        return C.fail(problem)
    if C.rate_limited("circle_create", 10, 3600):
        return C.fail("That's a lot of groups in one hour. Try again later.")
    me["last_seen"] = C.now()
    if len(_mine(me)) >= MAX_CIRCLES:
        return C.fail("%d groups at a time is the most. Leave one first." % MAX_CIRCLES)
    token = _secrets.token_urlsafe(16)
    c = app_tables.circles.add_row(name=title, owner=me, token=token, offset=sum(ord(ch) for ch in token) % len(K.CASES), matched=False, touched=C.now(), created=C.now(), closed=None)
    _add_member(c, me, name, industry, line)
    return C.ok(id=c.get_id())


def _find(token):
    if not isinstance(token, str) or not 8 <= len(token) <= 64:
        return None
    c = app_tables.circles.get(token=token)
    return c if c is not None and c["closed"] is None else None


@anvil.server.callable
def circle_invite(token):
    """Public: what an invitation shows before anyone joins. The group's name, its industries and its free seats; no member names."""
    c = _find(token)
    if c is None:
        return C.ok(found=False)
    members = _members(c)
    me = C.me()
    return C.ok(found=True, name=c["name"], taken=sorted(m["industry"] for m in members), left=SEATS - len(members), seats=SEATS, industries=INDUSTRIES, rules=RULES,
                signed_in=me is not None, mine=c.get_id() if me is not None and any(m["user"] == me for m in members) else None,
                my_name=C.first_name(me) if me is not None and me["display_name"] else "")


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_join(token, name, industry, line, rules):
    me = C.require_user()
    c = _find(token)
    if c is None:
        return C.fail("This invitation is no longer active. Ask for a new link.")
    c["touched"] = C.now()          # two people can't take the last seat, or the same industry, at the same moment
    members = _members(c)
    if any(m["user"] == me for m in members):
        return C.ok(id=c.get_id())
    for old in app_tables.circle_members.search(circle=c, user=me, status="removed"):
        return C.fail("You can't join this group again.")
    problem, name, industry, line = _card(name, industry, line, rules)
    if problem:
        return C.fail(problem)
    if len(members) >= SEATS:
        return C.fail("This group is full: five people is the most.")
    if any(m["industry"] == industry for m in members):
        return C.fail("Somebody from %s is in this group already. Everyone comes from a different industry." % industry.lower())
    if len(_mine(me)) >= MAX_CIRCLES:
        return C.fail("%d groups at a time is the most. Leave one first." % MAX_CIRCLES)
    _add_member(c, me, name, industry, line)
    return C.ok(id=c.get_id())


# ------------------------------------------------------------------------------------------- the group
def _post(p, me, reported):
    m = p["member"]
    hidden = bool(p["hidden"])
    return {"id": p.get_id(), "name": m["name"] if m is not None else "Someone", "industry": m["industry"] if m is not None else "", "mine": p["user"] == me, "kind": p["kind"],
            "text": "An admin hid this after a report." if hidden else p["text"], "hidden": hidden, "created": C.iso(p["created"]), "reported": p.get_id() in reported}


@anvil.server.callable(require_user=True)
def circle_get(circle_id, month=None):
    me = C.require_user()
    c, mem = _me_in(me, circle_id)
    if c is None or mem is None:
        return C.fail("You are not in this group.")
    now = month_of(C.now().date())
    first = month_of(C.aware(c["created"]).date())
    months = []
    y, m = int(now[:4]), int(now[5:7])
    while len(months) < 24 and "%04d-%02d" % (y, m) >= first:
        months.append("%04d-%02d" % (y, m))
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    month = month if isinstance(month, str) and month in months else now
    posts = sorted(app_tables.circle_posts.search(circle=c, month=month), key=lambda p: C.aware(p["created"]))
    mine = next((p for p in posts if p["kind"] == "take" and p["user"] == me), None)
    reported = set(r["post"].get_id() for r in app_tables.circle_reports.search(reporter=me, circle=c) if r["post"] is not None)
    case = case_for(c, month)
    return C.ok(id=c.get_id(), name=c["name"], month=month, months=months, case=dict(K.case_brief(case), story=list(case["story"])[:1]), rules=RULES, seats=SEATS, matched=bool(c["matched"]),
                owner=c["owner"] == me, token=c["token"] if not c["matched"] else None, reasons=list(REPORT_REASONS),
                members=[{"id": x.get_id(), "name": x["name"], "industry": x["industry"], "line": x["line"] or "", "me": x["user"] == me} for x in _members(c)],
                mine=_post(mine, me, reported) if mine is not None else None, waiting=sum(1 for p in posts if p["kind"] == "take" and p["user"] != me),
                takes=[_post(p, me, reported) for p in posts if p["kind"] == "take" and p["user"] != me] if mine is not None else [],
                comments=[_post(p, me, reported) for p in posts if p["kind"] == "comment"] if mine is not None else [], minimum=TAKE_MIN)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_say(circle_id, kind, text):
    """Your take on this month's case (once a month), or a comment for the whole group (after your take)."""
    me = C.require_user()
    c, mem = _me_in(me, circle_id)
    if c is None or mem is None:
        return C.fail("You are not in this group.")
    if kind not in ("take", "comment"):
        return C.fail("Write a take or a comment.")
    text = C.text(text, TAKE_MAX if kind == "take" else COMMENT_MAX, multiline=True)
    if len(text) < (TAKE_MIN if kind == "take" else 2):
        return C.fail("Write a little more first: at least %d characters." % (TAKE_MIN if kind == "take" else 2))
    month = month_of(C.now().date())
    mem["line"] = mem["line"] or ""        # locks my seat: two windows can't post two takes
    mine = list(app_tables.circle_posts.search(circle=c, user=me, month=month))
    took = any(p["kind"] == "take" for p in mine)
    if kind == "take" and took:
        return C.fail("You have posted your take this month. Delete it first if you want to write another one.")
    if kind == "comment" and not took:
        return C.fail("Post your own take first. Then you see the others and can answer them.")
    if len(mine) > COMMENTS_A_MONTH:
        return C.fail("%d comments a month is the most." % COMMENTS_A_MONTH)
    app_tables.circle_posts.add_row(circle=c, member=mem, user=me, month=month, kind=kind, text=text, created=C.now(), hidden=False)
    return C.ok()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_unsay(post_id):
    me = C.require_user()
    p = C.row_by_id(app_tables.circle_posts, post_id)
    if p is None or p["user"] != me:
        return C.fail("That isn't yours to delete.")
    _drop(p)
    return C.ok()


def _drop(post):
    for r in app_tables.circle_reports.search(post=post):
        r["post"] = None          # the report keeps its own copy of the text
    post.delete()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_report(post_id, reason):
    me = C.require_user()
    p = C.row_by_id(app_tables.circle_posts, post_id)
    if p is None or _me_in(me, p["circle"].get_id())[0] is None or p["user"] == me:
        return C.fail("That post doesn't exist any more.")
    if reason not in REPORT_REASONS:
        return C.fail("Pick a reason.")
    if C.rate_limited("circle_report", 20, 3600):
        return C.fail("That's a lot of reports in one hour. Try again later.")
    p["hidden"] = bool(p["hidden"])
    for _r in app_tables.circle_reports.search(post=p, reporter=me):
        return C.ok()
    app_tables.circle_reports.add_row(post=p, circle=p["circle"], reporter=me, reason=reason, copy=p["text"], created=C.now(), status="open", note="")
    return C.ok()


def _remove(circle, member, status):
    for p in list(app_tables.circle_posts.search(circle=circle, user=member["user"])):
        _drop(p)
    member.update(status=status, ended=C.now(), name="Former member", line="")
    circle["touched"] = C.now()
    left = [m for m in _members(circle) if m != member]
    if not left:
        circle.update(closed=C.now(), token=None)
    elif circle["owner"] == member["user"]:
        circle["owner"] = left[0]["user"]      # the longest-standing member can give out the link now


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_leave(circle_id):
    c, mem = _me_in(C.require_user(), circle_id)
    if c is None or mem is None:
        return C.fail("You are not in this group.")
    _remove(c, mem, "left")
    return C.ok()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_put_out(circle_id, member_id):
    """The person who started a group by invitation can ask somebody to leave. Matched groups have no owner: report instead."""
    me = C.require_user()
    c, _mem = _me_in(me, circle_id)
    m = C.row_by_id(app_tables.circle_members, member_id)
    if c is None or c["owner"] != me or m is None or m["circle"] != c or m["status"] != "active" or m["user"] == me:
        return C.fail("Only the person who started the group can do that.")
    _remove(c, m, "removed")
    return C.ok()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_new_link(circle_id):
    """The old invitation stops working at once."""
    me = C.require_user()
    c, _mem = _me_in(me, circle_id)
    if c is None or c["owner"] != me:
        return C.fail("Only the person who started the group can do that.")
    c["token"] = _secrets.token_urlsafe(16)
    return C.ok(token=c["token"])


# ------------------------------------------------------------------------------------------- being matched, only when asked for
@tables.in_transaction
def _match():
    """Five waiting people from five industries become a group; the ones who waited longest go first. Their wishes are deleted in the
    same transaction, so nobody ends up in two groups."""
    picked: list = []
    for w in app_tables.circle_wishes.search(tables.order_by("created", ascending=True)):
        u = w["user"]
        if u is None or u["enabled"] is False or any(p["industry"] == w["industry"] or p["user"] == u for p in picked) or len(_mine(u)) >= MAX_CIRCLES:
            continue
        picked.append(w)
        if len(picked) == SEATS:
            break
    if len(picked) < SEATS:
        return False
    token = _secrets.token_urlsafe(16)
    c = app_tables.circles.add_row(name="Peer group of " + C.now().strftime("%B %Y"), owner=None, token=None, offset=sum(ord(ch) for ch in token) % len(K.CASES), matched=True, touched=C.now(),
                                   created=C.now(), closed=None)
    for w in picked:
        _add_member(c, w["user"], w["name"], w["industry"], w["line"] or "")
        w.delete()
    return True


@anvil.server.callable(require_user=True)
def circle_wish(name, industry, line, rules, seen):
    """Ask to be matched. seen=True: the member ticked that they read what the others will see."""
    me = C.require_user()
    problem, name, industry, line = _card(name, industry, line, rules)
    if problem:
        return C.fail(problem)
    if seen is not True:
        return C.fail("Tick that you know what the other four will see.")
    if len(_mine(me)) >= MAX_CIRCLES:
        return C.fail("%d groups at a time is the most. Leave one first." % MAX_CIRCLES)
    _set_wish(me, name, industry, line)
    _match()
    return C.ok(matched=app_tables.circle_wishes.get(user=me) is None)


@tables.in_transaction
def _set_wish(me, name, industry, line):
    me["last_seen"] = C.now()
    w = app_tables.circle_wishes.get(user=me)
    if w is None:
        app_tables.circle_wishes.add_row(user=me, name=name, industry=industry, line=line, created=C.now())
    else:
        w.update(name=name, industry=industry, line=line)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def circle_unwish():
    w = app_tables.circle_wishes.get(user=C.require_user())
    if w is not None:
        w.delete()
    return C.ok()


# ------------------------------------------------------------------------------------------- admin
@anvil.server.callable(require_user=True)
def admin_circles():
    C.require_admin()
    out = []
    for r in app_tables.circle_reports.search(tables.order_by("created", ascending=False)):
        p = r["post"]
        out.append({"id": r.get_id(), "reason": r["reason"], "text": r["copy"], "created": C.iso(r["created"]), "status": r["status"], "group": r["circle"]["name"] if r["circle"] is not None else "",
                    "by": C.name_of(r["reporter"]), "about": p["member"]["name"] if p is not None and p["member"] is not None else "Deleted by its writer", "gone": p is None, "hidden": bool(p is not None and p["hidden"])})
        if len(out) >= 200:
            break
    out.sort(key=lambda x: x["status"] != "open")
    return C.ok(items=out, groups=len(app_tables.circles.search(closed=None)), waiting=len(app_tables.circle_wishes.search()))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def admin_circle_report(report_id, action):
    """action: "hide" the post, "remove" its writer from the group, or "fine" (nothing wrong; a hidden post comes back)."""
    C.require_admin()
    r = C.row_by_id(app_tables.circle_reports, report_id)
    if r is None or action not in ("hide", "remove", "fine"):
        return C.fail("That report doesn't exist.")
    p = r["post"]
    if action == "remove" and p is not None and p["member"] is not None and p["member"]["status"] == "active":
        _remove(p["circle"], p["member"], "removed")
    elif p is not None:
        p["hidden"] = action != "fine"
    r["status"] = {"hide": "hidden", "remove": "member removed", "fine": "left as it is"}[action]
    return C.ok()


def report_count():
    return len(app_tables.circle_reports.search(status="open"))
