"""Coach workspace (2026-12-27): an independent coach invites their own clients, gives one a case, and reads the answer before the session,
but only after the client RELEASED it. Rules that must never bend:
  - every coach call starts from _link(me, id): a coach reaches only their own clients, and nobody else's
  - the coach never learns whether something was written before it is released ("Not released yet")
  - a released answer is a copy made at that moment; the client can take it back, and leaving hides everything from the coach at once
  - the client keeps every task and answer, also after leaving (coaching_file downloads them)
  - notes are the coach's own: no callable for clients ever returns them, coaching pages say that the coach takes notes
  - no emails: the coach copies the invitation link and sends it themselves
Free: one client at a time (invited or active). More, up to MAX_CLIENTS, with the one-time purchase (Lifetime.unlocked).
Invoices: the coach types their own details and tax lines; the server only adds up (whole cents, half up). No tax advice anywhere.
Tables: coaches, coach_clients, coach_tasks, coach_invoices; own_cases.shared -> coach_clients.
"""
import datetime as dt
import re
import secrets as _secrets
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import Curriculum as K
from . import Files
from . import Lifetime
from . import common as C
from .content_hostile import DECISIONS

FREE_CLIENTS, MAX_CLIENTS, MAX_TASKS, MAX_INVOICES = 1, 40, 60, 500
TEXT_MAX, NOTES_MAX, REPLY_MAX = 6000, 12000, 3000
KINDS = {"challenge": "A case from the programs", "hostile": "A decision to defend", "own": "A question of your own"}
HOSTILE = {d["id"]: d for d in DECISIONS}
SELLER = {"business": 120, "address": 400, "tax_ids": 300, "payment": 500, "prefix": 8}
MAX_LINES, MAX_TAXES, MONEY_MAX = 12, 2, 100000000      # one price: at most 1,000,000.00
CURRENCY = re.compile(r"^[A-Z]{3}$")


# ------------------------------------------------------------------------------------------- who is who
def _coach(user):
    return app_tables.coaches.get(user=user) if user is not None else None


def _link(user, link_id):
    r = C.row_by_id(app_tables.coach_clients, link_id)
    return r if r is not None and r["coach"] == user else None


def _client_link(user, link_id):
    r = C.row_by_id(app_tables.coach_clients, link_id)
    return r if r is not None and r["client"] == user else None


def _find(token):
    if not isinstance(token, str) or not 8 <= len(token) <= 64:
        return None
    return app_tables.coach_clients.get(token=token)


def _who(coach_user):
    c = _coach(coach_user)
    return {"name": (c["name"] if c is not None else "") or C.name_of(coach_user), "practice": (c["practice"] if c is not None else "") or ""}


def my_coaches(user):
    """The coaches a member works with now (page Mine uses it to share a case)."""
    return [{"id": r.get_id(), "name": _who(r["coach"])["name"]} for r in app_tables.coach_clients.search(client=user, status="active")]


def assigned(user, kind, ref):
    """True when a coach gave this member that case and it is still theirs to do: it then opens without a purchase of their own.
    Only while the coach has lifetime access (a free coach can give only what is free for everybody)."""
    if user is None:
        return False
    for t in app_tables.coach_tasks.search(client=user, kind=kind, ref=ref, removed=False):
        if t["link"] is not None and t["link"]["status"] == "active" and Lifetime.unlocked(t["coach"], was_free=False):
            return True
    return False


def _name(link):
    """How the coach sees a client: their own label, and the name the client typed. Never an email address."""
    return {"label": link["label"] or "Client", "name": C.name_of(link["client"]) if link["client"] is not None else ""}


# ------------------------------------------------------------------------------------------- the coach
def _row(link):
    tasks = list(app_tables.coach_tasks.search(link=link, removed=False))
    active = link["status"] == "active"
    return dict(_name(link), id=link.get_id(), status=link["status"], token=link["token"] if link["status"] == "invited" else None,
                joined=C.iso(link["joined"]), ended=C.iso(link["ended"]), tasks=len(tasks), released=sum(1 for t in tasks if active and t["released"] is not None),
                to_read=sum(1 for t in tasks if active and t["released"] is not None and not t["reply"]))


def _open_links(user):
    return [r for r in app_tables.coach_clients.search(coach=user) if r["status"] in ("invited", "active")]


@anvil.server.callable(require_user=True)
def coach_home():
    me = C.require_user()
    c = _coach(me)
    if c is None:
        return C.ok(started=False, name=me["display_name"] or "", free=FREE_CLIENTS, most=MAX_CLIENTS)
    rows = sorted(app_tables.coach_clients.search(coach=me), key=lambda r: (r["status"] == "ended", r["label"] or ""))
    return C.ok(started=True, name=c["name"], practice=c["practice"] or "", clients=[_row(r) for r in rows], free=FREE_CLIENTS, most=MAX_CLIENTS,
                used=len(_open_links(me)), unlocked=Lifetime.unlocked(me))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_start(name, practice):
    """Open the workspace, or change the name and practice clients see."""
    me = C.require_user()
    name, practice = C.text(name, 80), C.text(practice, 120)
    if len(name) < 2:
        return C.fail("Type the name your clients know you by.")
    me["last_seen"] = C.now()
    c = _coach(me)
    if c is None:
        app_tables.coaches.add_row(user=me, name=name, practice=practice, details={}, next_no=1, touched=C.now(), created=C.now())
    else:
        c.update(name=name, practice=practice)
    return C.ok()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_invite(label):
    me = C.require_user()
    c = _coach(me)
    if c is None:
        return C.fail("Open your workspace first.")
    label = C.text(label, 60)
    if len(label) < 2:
        return C.fail("Give this client a name or initials only you will see.")
    if C.rate_limited("coach_invite", 60, 3600):
        return C.fail("That's a lot of invitations in one hour. Try again later.")
    c["touched"] = C.now()          # two invitations at the same moment can't both be the free one
    n = len(_open_links(me))
    if n >= FREE_CLIENTS and not Lifetime.unlocked(me):
        return dict(C.fail("One client at a time is free. More clients come with lifetime access."), locked="lifetime")
    if n >= MAX_CLIENTS:
        return C.fail("%d clients at a time is the most." % MAX_CLIENTS)
    link = app_tables.coach_clients.add_row(coach=me, client=None, label=label, token=_secrets.token_urlsafe(16), status="invited", created=C.now(),
                                            joined=None, ended=None, notes="", rev=0)
    return C.ok(client=_row(link))


def _task(t, coach_side):
    """One task. For the coach: the answer only once it is released and the client is still here."""
    out = {"id": t.get_id(), "kind": t["kind"], "kind_name": KINDS.get(t["kind"], ""), "ref": t["ref"], "title": t["title"], "text": t["text"] or "", "due": C.iso(t["due"]),
           "created": C.iso(t["created"]), "released": C.iso(t["released"]), "reply": t["reply"] or "", "removed": bool(t["removed"]), "answer": t["answer"] if t["released"] else None}
    if coach_side:
        if t["link"]["status"] != "active":
            out.update(released=None, answer=None)
    else:
        out["draft"] = t["draft"] or ""
        out["link_id"] = t["link"].get_id()
        out["coach"] = _who(t["coach"])["name"]
        out["active"] = t["link"]["status"] == "active"
    return out


def _invoice_brief(r):
    return {"id": r.get_id(), "number": r["number"], "day": C.iso(r["day"]), "total": money(r["total_cents"]), "currency": r["currency"], "void": bool(r["void"]),
            "client": (r["body"] or {}).get("client", "")}


def choices(user):
    """What a coach may give: everything with lifetime access, else what is free for everybody."""
    full = Lifetime.unlocked(user)
    out = [{"key": "challenge:" + cid, "name": "%s (%s)" % (K.CHALLENGES[cid]["title"], K.MODULES[K.CHALLENGES[cid]["module"]]["title"])}
           for cid in K.CALL_ROTATION if full or K.MODULES[K.CHALLENGES[cid]["module"]]["n"] == 1]
    return out + [{"key": "hostile:" + d["id"], "name": "Defend: " + d["title"]} for d in DECISIONS if full or d["free"]]


@anvil.server.callable(require_user=True)
def coach_client(link_id):
    from . import OwnCases
    me = C.require_user()
    link = _link(me, link_id)
    if link is None:
        return C.fail("That client isn't in your workspace.")
    tasks = app_tables.coach_tasks.search(tables.order_by("created", ascending=False), link=link, removed=False)
    shared = [OwnCases.structured(r) for r in app_tables.own_cases.search(shared=link)] if link["status"] == "active" else []
    return C.ok(client=_row(link), notes=link["notes"] or "", rev=int(link["rev"] or 0), tasks=[_task(t, True) for t in tasks], shared=shared,
                invoices=[_invoice_brief(r) for r in app_tables.coach_invoices.search(tables.order_by("created", ascending=False), link=link)],
                choices=choices(me), notes_max=NOTES_MAX)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_notes(link_id, text, rev):
    """Private notes. If another window saved in between, both texts are kept, one under the other."""
    me = C.require_user()
    link = _link(me, link_id)
    if link is None:
        return C.fail("That client isn't in your workspace.")
    text = C.text(text, NOTES_MAX, multiline=True)
    old, merged = link["notes"] or "", False
    if int(link["rev"] or 0) != C.whole(rev, 0, 10 ** 6, -1) and old.strip() and old != text:
        text, merged = text + "\n\n(Saved in another window:)\n" + old, True
        if len(text) > 4 * NOTES_MAX:
            return C.fail("These notes changed in another window and are too long to put together. Copy yours, then reload.")
    link.update(notes=text, rev=int(link["rev"] or 0) + 1)
    return C.ok(notes=text, rev=int(link["rev"]), merged=merged)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_assign(link_id, kind, ref=None, title=None, text=None, due=None):
    me = C.require_user()
    link = _link(me, link_id)
    if link is None or link["status"] != "active":
        return C.fail("This client hasn't joined yet, or is no longer with you.")
    text = C.text(text, TEXT_MAX, multiline=True)
    if kind == "challenge":
        ch = K.CHALLENGES.get(ref) if isinstance(ref, str) else None
        if ch is None or not ch.get("module"):
            return C.fail("Pick a case from the list.")
        title, free = ch["title"], K.MODULES[ch["module"]]["n"] == 1
    elif kind == "hostile":
        d = HOSTILE.get(ref) if isinstance(ref, str) else None
        if d is None:
            return C.fail("Pick a decision from the list.")
        title, free = d["title"], d["free"]
    elif kind == "own":
        title, ref, free = C.text(title, 120), "", True
        if len(title) < 3 or len(text) < 20:
            return C.fail("Give your question a title and a few lines (20 characters).")
    else:
        return C.fail("Pick what to give.")
    if not free and not Lifetime.unlocked(me):
        return dict(C.fail("This case opens for you and your clients with lifetime access."), locked="lifetime")
    if len(app_tables.coach_tasks.search(link=link, removed=False)) >= MAX_TASKS:
        return C.fail("%d tasks for one client is the most. Remove an old one first." % MAX_TASKS)
    today = C.now().date()
    when = C.day(due, today - dt.timedelta(days=1), today + dt.timedelta(days=400))
    link["rev"] = int(link["rev"] or 0)
    t = app_tables.coach_tasks.add_row(link=link, coach=me, client=link["client"], kind=kind, ref=ref, title=title, text=text, due=when, created=C.now(),
                                       draft="", answer=None, released=None, reply="", removed=False)
    return C.ok(task=_task(t, True))


def _coach_task(user, task_id):
    t = C.row_by_id(app_tables.coach_tasks, task_id)
    return t if t is not None and t["coach"] == user else None


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_unassign(task_id):
    """Take a task off the list. The client keeps whatever they wrote for it."""
    t = _coach_task(C.require_user(), task_id)
    if t is None:
        return C.fail("That task isn't yours.")
    t["removed"] = True
    return C.ok()


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_reply(task_id, text):
    """A written reply the client sees next to their answer. Only to an answer that is released now."""
    t = _coach_task(C.require_user(), task_id)
    if t is None or t["link"]["status"] != "active" or t["released"] is None:
        return C.fail("There is no released answer to reply to.")
    t["reply"] = C.text(text, REPLY_MAX, multiline=True)
    return C.ok(task=_task(t, True))


def _end(link):
    link.update(status="ended", ended=C.now(), token=None)
    for r in app_tables.own_cases.search(shared=link):
        r["shared"] = None


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_end(link_id):
    """Stop working together. An invitation nobody used is deleted; else the client keeps their answers and the coach keeps notes and invoices."""
    link = _link(C.require_user(), link_id)
    if link is None:
        return C.fail("That client isn't in your workspace.")
    if link["status"] == "invited":
        link.delete()
        return C.ok(deleted=True)
    if link["status"] == "active":
        _end(link)
    return C.ok(deleted=False)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_forget(link_id):
    """Delete the notes and the label of a client who left. Invoices stay (they are the coach's own records)."""
    link = _link(C.require_user(), link_id)
    if link is None or link["status"] != "ended":
        return C.fail("Only a client who is no longer with you can be cleared.")
    link.update(notes="", label="Former client", rev=int(link["rev"] or 0) + 1)
    return C.ok()


# ------------------------------------------------------------------------------------------- the client
@anvil.server.callable
def coaching_invite(token):
    """Public: who invites, before anyone signs up."""
    link = _find(token)
    if link is None or link["status"] == "ended":
        return C.ok(found=False)
    me = C.me()
    if link["status"] == "active":
        return C.ok(found=me is not None and link["client"] == me, joined=True, id=link.get_id() if me is not None and link["client"] == me else None)
    return C.ok(found=True, joined=False, own=me is not None and link["coach"] == me, coach=_who(link["coach"]), signed_in=me is not None)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coaching_join(token):
    me = C.require_user()
    link = _find(token)
    if link is None or link["status"] != "invited":
        if link is not None and link["client"] == me and link["status"] == "active":
            return C.ok(id=link.get_id())
        return C.fail("This invitation has been used or taken back. Ask your coach for a new link.")
    if link["coach"] == me:
        return C.fail("This is your own invitation. Send it to your client.")
    for other in app_tables.coach_clients.search(coach=link["coach"], client=me, status="active"):
        return C.ok(id=other.get_id())
    link.update(client=me, status="active", joined=C.now())
    return C.ok(id=link.get_id())


@anvil.server.callable(require_user=True)
def coaching_home():
    """The client's side: who coaches them, and every task they ever got (also after leaving)."""
    me = C.require_user()
    links = sorted(app_tables.coach_clients.search(client=me), key=lambda r: r["status"] != "active")
    tasks = [_task(t, False) for t in app_tables.coach_tasks.search(tables.order_by("created", ascending=False), client=me)
             if not t["removed"] or t["draft"] or t["answer"] is not None]
    return C.ok(coaches=[dict(_who(r["coach"]), id=r.get_id(), active=r["status"] == "active", joined=C.iso(r["joined"])) for r in links], tasks=tasks, text_max=TEXT_MAX)


def _own_task(user, task_id):
    t = C.row_by_id(app_tables.coach_tasks, task_id)
    return t if t is not None and t["client"] == user else None


def _snapshot(user, t):
    """The answer as it is now: {text, mark, at} or None when there is nothing to release yet."""
    from . import Hostile
    if t["kind"] == "challenge":
        for a in app_tables.attempts.search(tables.order_by("created", ascending=False), user=user, challenge=t["ref"]):
            return {"text": a["answer"] or "", "mark": "Own mark: %d%%" % int(a["score"] or 0), "at": C.iso(a["created"])}
        return None
    if t["kind"] == "hostile":
        for r in app_tables.hostile_runs.search(tables.order_by("started", ascending=False), user=user, decision=t["ref"]):
            if r["finished"] is not None:
                return {"text": Hostile.as_text(HOSTILE[t["ref"]], r["texts"] or []), "mark": "%d of 3 replies answered the question" % int(r["held"] or 0), "at": C.iso(r["finished"])}
        return None
    text = (t["draft"] or "").strip()
    return {"text": text, "mark": "", "at": C.iso(C.now())} if len(text) >= 20 else None


@anvil.server.callable(require_user=True)
def coaching_task(task_id):
    me = C.require_user()
    t = _own_task(me, task_id)
    if t is None:
        return C.fail("That task isn't yours.")
    snap = _snapshot(me, t)
    return C.ok(task=_task(t, False), ready=snap is not None, latest=snap, text_max=TEXT_MAX)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coaching_draft(task_id, text):
    """The client's private draft for a question the coach wrote. The coach can't see it, or that it exists."""
    t = _own_task(C.require_user(), task_id)
    if t is None or t["kind"] != "own":
        return C.fail("That task isn't yours.")
    t["draft"] = C.text(text, TEXT_MAX, multiline=True)
    return C.ok(ready=len(t["draft"].strip()) >= 20)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coaching_release(task_id, on=True):
    """Show the coach a copy of the answer as it is now, or take it back."""
    me = C.require_user()
    t = _own_task(me, task_id)
    if t is None:
        return C.fail("That task isn't yours.")
    if not on:
        t.update(answer=None, released=None)
        return C.ok(task=_task(t, False))
    if t["link"]["status"] != "active" or t["removed"]:
        return C.fail("You are no longer working with this coach.")
    snap = _snapshot(me, t)
    if snap is None:
        return C.fail("Write your answer first, then release it.")
    t.update(answer=snap, released=C.now())
    return C.ok(task=_task(t, False))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coaching_leave(link_id):
    """The coach loses sight of everything at once. The client keeps all tasks, answers and replies."""
    link = _client_link(C.require_user(), link_id)
    if link is None:
        return C.fail("You are not with that coach.")
    if link["status"] == "active":
        _end(link)
    return C.ok()


@anvil.server.callable(require_user=True)
def coaching_file(link_id):
    """Everything the client did with one coach, as a text file."""
    me = C.require_user()
    link = _client_link(me, link_id)
    if link is None:
        return C.fail("You are not with that coach.")
    out = ["My work with " + _who(link["coach"])["name"], ""]
    for t in app_tables.coach_tasks.search(tables.order_by("created", ascending=True), link=link):
        snap = t["answer"] or _snapshot(me, t)
        out += ["", (t["title"] or "Task").upper(), t["text"] or "", "", "My answer:", snap["text"] if snap else "(nothing written)"]
        if t["reply"]:
            out += ["", "Reply from my coach:", t["reply"]]
    return C.ok(file=Files.plain("My coaching work", "\n".join(out)))


# ------------------------------------------------------------------------------------------- invoices
def scaled(value, places, high):
    """A number typed by the coach ("1,234.50") -> whole number of 10^-places, or None when it is no number, negative or above `high`."""
    s = str(value if value is not None else "").strip().replace(" ", "").replace("\u00a0", "")
    if re.match(r"^\d{1,3}(,\d{3})+(\.\d+)?$", s):
        s = s.replace(",", "")
    s = s.replace(",", ".")
    if len(s) > 16 or not re.match(r"^\d+(\.\d*)?$|^\.\d+$", s):
        return None
    try:
        n = int((Decimal(s) * (10 ** places)).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError):
        return None
    return n if 0 <= n <= high else None


def _part(n, by):
    return int((Decimal(n) / Decimal(by)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def money(cents):
    cents = int(cents or 0)
    return "{:,}.{:02d}".format(cents // 100, cents % 100)


def _plain(n, places):
    return ("%.*f" % (places, n / float(10 ** places))).rstrip("0").rstrip(".")


def add_up(lines, taxes):
    """(problem or None, lines, taxes, subtotal, total): whole cents; every tax is worked out on the subtotal."""
    out: list = []
    for x in (lines if isinstance(lines, (list, tuple)) else [])[:MAX_LINES]:
        x = x if isinstance(x, dict) else {}
        what = C.text(x.get("text"), 160)
        if not what and not str(x.get("price") or "").strip():
            continue
        qty = scaled(x.get("qty") if str(x.get("qty") or "").strip() else "1", 2, 99900)
        price = scaled(x.get("price"), 2, MONEY_MAX)
        if qty is None or price is None:
            return "“%s”: type the quantity (up to 999) and the price (up to 1,000,000) as plain numbers." % (what or "A line")[:60], [], [], 0, 0
        out.append({"text": what or "Coaching", "qty": _plain(qty, 2), "price": money(price), "cents": _part(qty * price, 100)})
    if not out:
        return "Add at least one line with a price.", [], [], 0, 0
    subtotal = sum(l["cents"] for l in out)
    tax_out: list = []
    for x in (taxes if isinstance(taxes, (list, tuple)) else [])[:MAX_TAXES]:
        x = x if isinstance(x, dict) else {}
        name = C.text(x.get("name"), 40)
        if not name and not str(x.get("rate") or "").strip():
            continue
        rate = scaled(str(x.get("rate") or "").replace("%", ""), 3, 50000)
        if rate is None or not name:
            return "A tax line needs a name and a rate between 0 and 50.", [], [], 0, 0
        tax_out.append({"name": name, "rate": _plain(rate, 3), "cents": _part(subtotal * rate, 100000)})
    for l in out + tax_out:
        l["amount"] = money(l["cents"])
    return None, out, tax_out, subtotal, subtotal + sum(t["cents"] for t in tax_out)


def _seller(c):
    d = c["details"] or {}
    return {k: str(d.get(k) or "") for k in SELLER}


def _invoice(r):
    return dict(_invoice_brief(r), due=C.iso(r["due"]), body=r["body"] or {}, link_id=r["link"].get_id() if r["link"] is not None else None)


@anvil.server.callable(require_user=True)
def coach_invoices():
    """The coach's own details, the next number and every invoice."""
    me = C.require_user()
    c = _coach(me)
    if c is None:
        return C.fail("Open your workspace first.")
    rows = app_tables.coach_invoices.search(tables.order_by("created", ascending=False), coach=me)
    return C.ok(seller=_seller(c), next_no=int(c["next_no"] or 1), items=[_invoice_brief(r) for r in rows], max_lines=MAX_LINES, max_taxes=MAX_TAXES,
                clients=[{"id": r.get_id(), "label": r["label"] or "Client"} for r in app_tables.coach_clients.search(coach=me) if r["status"] != "invited"])


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_details(details, next_no=None):
    me = C.require_user()
    c = _coach(me)
    if c is None:
        return C.fail("Open your workspace first.")
    d = C.fields(details, SELLER)
    n = C.whole(next_no, 1, 999999, int(c["next_no"] or 1))
    c.update(details=d, next_no=max(n, int(c["next_no"] or 1)))       # a number never goes back: two invoices would share it
    return C.ok(seller=_seller(c), next_no=int(c["next_no"]))


@anvil.server.callable(require_user=True)
def coach_sum(lines, taxes):
    """The sums while the coach types; nothing is saved."""
    C.require_user()
    problem, l, t, subtotal, total = add_up(lines, taxes)
    return C.fail(problem) if problem else C.ok(lines=l, taxes=t, subtotal=money(subtotal), total=money(total))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_invoice_new(link_id, client, lines, taxes, currency, day, due=None, note=None):
    me = C.require_user()
    c = _coach(me)
    link = _link(me, link_id) if link_id else None
    if c is None or (link_id and link is None):
        return C.fail("That client isn't in your workspace.")
    seller = _seller(c)
    if not seller["business"]:
        return C.fail("Fill in your own details first: your name or business goes on top of the invoice.")
    client = C.text(client, 400, multiline=True)
    if len(client) < 2:
        return C.fail("Type who the invoice is for.")
    currency = C.text(currency, 3).upper()
    if not CURRENCY.match(currency):
        return C.fail("Type the currency as three letters, for example CAD.")
    today = C.now().date()
    on = C.day(day, today - dt.timedelta(days=730), today + dt.timedelta(days=366))
    if on is None:
        return C.fail("Pick the date of the invoice.")
    by = C.day(due, on, on + dt.timedelta(days=366)) if due else None
    problem, l, t, subtotal, total = add_up(lines, taxes)
    if problem:
        return C.fail(problem)
    if len(app_tables.coach_invoices.search(coach=me)) >= MAX_INVOICES:
        return C.fail("%d invoices is the most this workspace keeps." % MAX_INVOICES)
    no = int(c["next_no"] or 1)
    c.update(next_no=no + 1, touched=C.now())
    r = app_tables.coach_invoices.add_row(coach=me, link=link, number="%s%04d" % (seller["prefix"], no), day=on, due=by, total_cents=total, currency=currency, void=False, created=C.now(),
                                          body={"seller": seller, "client": client, "lines": l, "taxes": t, "subtotal": money(subtotal), "note": C.text(note, 400, multiline=True)})
    return C.ok(invoice=_invoice(r))


def _coach_invoice(user, invoice_id):
    r = C.row_by_id(app_tables.coach_invoices, invoice_id)
    return r if r is not None and r["coach"] == user else None


@anvil.server.callable(require_user=True)
def coach_invoice(invoice_id):
    r = _coach_invoice(C.require_user(), invoice_id)
    return C.ok(invoice=_invoice(r)) if r is not None else C.fail("That invoice isn't yours.")


@anvil.server.callable(require_user=True)
@tables.in_transaction
def coach_invoice_void(invoice_id):
    """An invoice is never deleted or changed: the number stays used, and the sheet says VOID."""
    r = _coach_invoice(C.require_user(), invoice_id)
    if r is None:
        return C.fail("That invoice isn't yours.")
    r["void"] = True
    return C.ok(invoice=_invoice(r))
