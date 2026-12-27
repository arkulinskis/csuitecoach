"""One-page board memo (2026-12-27): decision, options, risk, ask. Length and clarity are checked by STATED rules (check()), no AI.

Every rule shows its name, whether the memo passes, and the words it found, so nobody has to guess. A memo can be saved, printed or
downloaded with failing rules: the rules advise. Print: page Memo, one A4 page (css .memo-sheet). Private to its member.
Two windows: a save says which version it started from (rev); a save on an old version becomes a second memo, so nothing is lost.
Table memos: user, title, body, rev, created, updated.
"""
import datetime as dt
import re

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import Files
from . import common as C

LIMITS = {"to": 80, "sender": 80, "decision": 600, "why": 900, "risk": 600, "stop": 300, "ask": 400}
OPTION_LIMITS = {"name": 80, "good": 240, "bad": 240}
TITLE_MAX, MAX_OPTIONS, MAX_MEMOS = 120, 4, 50
WORDS_MAX, DECISION_WORDS, SENTENCE_AVG, SENTENCE_MAX = 350, 45, 22, 35

I = re.IGNORECASE
VERB = re.compile(r"\b(approve|close|open|buy|sell|hire|appoint|stop|start|launch|cut|raise|lower|invest|move|merge|replace|keep|leave|reject|accept|sign|pay|build|end|delay|recall|change|choose|"
                  r"reduce|increase|extend|cancel|split|spend|fund|enter|exit|renew|outsource|drop|adopt|make|give|take|set|put)\b", I)
NUMBER = re.compile(r"\d")
MONTH = r"(jan(uary)?|feb(ruary)?|mar(ch)?|apr(il)?|may|june?|july?|aug(ust)?|sep(t|tember)?|oct(ober)?|nov(ember)?|dec(ember)?)"
DATE = re.compile(r"\b(\d{1,2}(st|nd|rd|th)?\s+(of\s+)?%s|%s\s+\d{1,4}|(mon|tues|wednes|thurs|fri|satur|sun)day|today|tomorrow|tonight|\d{4}-\d\d-\d\d|q[1-4]|20\d\d|"
                  r"(by|before|until|in|this|next|end of) (the )?(end of |next |this )?(%s|week|month|quarter|year|meeting))\b" % (MONTH, MONTH, MONTH), I)
FUZZY = re.compile(r"\b(synerg\w+|leverag\w+|holistic\w*|robust|strategic(?:ally)?|stakeholders?|transformati\w+|optimi[sz]\w+|streamlin\w+|best[- ]in[- ]class|world[- ]class|right[- ]?siz\w+|"
                   r"value[- ]add\w*|win[- ]win|seamless\w*|proactive\w*|going forward|in due course|as soon as possible|asap|soon|shortly|significant(?:ly)?|substantial(?:ly)?|various|"
                   r"hopefully|ideally|as appropriate|where possible|some degree|a number of)\b", I)


def words(text):
    return re.findall(r"[^\s]+", text or "")


def sentences(text):
    return [s for s in (x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", text or "")) if s]


def clean(body):
    body = body if isinstance(body, dict) else {}
    out: dict = C.fields(body, LIMITS)
    options = []
    given = body.get("options")
    for o in (given if isinstance(given, (list, tuple)) else [])[:MAX_OPTIONS]:
        o = C.fields(o, OPTION_LIMITS)
        o = {k: C.text(v, OPTION_LIMITS[k]) for k, v in o.items()}
        if any(o.values()):
            options.append(o)
    out["options"] = options
    day = C.day(body.get("day"), dt.date(2000, 1, 1), dt.date(2100, 12, 31))
    out["day"] = day.isoformat() if day else ""
    return out


def check(b):
    """[{ok, rule, detail}], in the order a reader meets them."""
    options = [o for o in b["options"] if o["name"]]
    body = [b["decision"], b["why"], b["risk"], b["stop"], b["ask"]] + [v for o in b["options"] for v in o.values()]
    total = sum(len(words(t)) for t in body)
    sents = [s for t in body for s in sentences(t)]
    lengths = [len(words(s)) for s in sents]
    longest = max(lengths) if lengths else 0
    avg = int(round(sum(lengths) / float(len(lengths)))) if lengths else 0
    fuzzy = list(dict.fromkeys(m.group(0).lower() for t in body for m in FUZZY.finditer(t)))
    n_dec = len(words(b["decision"]))
    verb = VERB.search(b["decision"])
    unfair = [o["name"] for o in options if not o["bad"]]
    out = [
        {"key": "decision", "ok": bool(verb) and 0 < n_dec <= DECISION_WORDS, "rule": "The decision says what will be done, in %d words or fewer" % DECISION_WORDS,
         "detail": "Nothing written yet." if not n_dec else "%d words%s" % (n_dec, ", and no verb that decides something (close, buy, hire, stop ...)." if not verb else ". It decides: “%s”." % verb.group(0))},
        {"key": "options", "ok": len(options) >= 2, "rule": "At least two options were looked at", "detail": "%d named." % len(options)},
        {"key": "against", "ok": bool(options) and not unfair, "rule": "Every option has something against it, also yours",
         "detail": "Missing for: %s." % ", ".join(unfair) if unfair else ("Each one has." if options else "No options yet.")},
        {"key": "number", "ok": bool(NUMBER.search(b["decision"] + b["why"] + b["ask"])), "rule": "There is a figure in the decision, the reason or the ask",
         "detail": "Found one." if NUMBER.search(b["decision"] + b["why"] + b["ask"]) else "No figure in any of the three."},
        {"key": "risk", "ok": len(words(b["risk"])) >= 5, "rule": "The biggest risk is named", "detail": "%d words." % len(words(b["risk"]))},
        {"key": "stop", "ok": bool(NUMBER.search(b["stop"]) or DATE.search(b["stop"])), "rule": "The stopping point has a number or a date",
         "detail": "Nothing written yet." if not b["stop"] else ("It has." if NUMBER.search(b["stop"]) or DATE.search(b["stop"]) else "Neither found.")},
        {"key": "ask", "ok": bool(DATE.search(b["ask"])), "rule": "The ask says by when", "detail": "Nothing written yet." if not b["ask"] else ("It does." if DATE.search(b["ask"]) else "No date found.")},
        {"key": "length", "ok": 0 < total <= WORDS_MAX, "rule": "%d words or fewer, so it fits on one page" % WORDS_MAX, "detail": "%d words." % total},
        {"key": "sentences", "ok": bool(lengths) and avg <= SENTENCE_AVG and longest <= SENTENCE_MAX,
         "rule": "Sentences of %d words on average, none over %d" % (SENTENCE_AVG, SENTENCE_MAX), "detail": "Average %d, longest %d." % (avg, longest)},
        {"key": "fuzzy", "ok": bool(total) and not fuzzy, "rule": "No words that every company uses", "detail": "Found: %s." % ", ".join(fuzzy[:6]) if fuzzy else "None found."},
    ]
    return out


def _mine(user, memo_id):
    r = C.row_by_id(app_tables.memos, memo_id)
    return r if r is not None and r["user"] == user else None


def _view(r):
    b = clean(r["body"])
    return dict(b, id=r.get_id(), title=r["title"] or "Untitled memo", rev=int(r["rev"] or 0), updated=C.iso(r["updated"]))


@anvil.server.callable(require_user=True)
def memo_list():
    me = C.require_user()
    rows = app_tables.memos.search(tables.order_by("updated", ascending=False), user=me)
    out = []
    for r in rows:
        done = check(clean(r["body"]))
        out.append({"id": r.get_id(), "title": r["title"] or "Untitled memo", "updated": C.iso(r["updated"]), "passed": sum(1 for x in done if x["ok"]), "rules": len(done)})
    return C.ok(items=out, limits=dict(LIMITS, title=TITLE_MAX, option=OPTION_LIMITS), max_options=MAX_OPTIONS, most=MAX_MEMOS)


@anvil.server.callable(require_user=True)
def memo_get(memo_id):
    me = C.require_user()
    r = _mine(me, memo_id)
    if r is None:
        return C.fail("That memo doesn't exist, or it isn't yours.")
    v = _view(r)
    return C.ok(memo=v, checks=check(v))


@anvil.server.callable(require_user=True)
def memo_check(body):
    """The rules on a memo that isn't saved yet."""
    C.require_user()
    return C.ok(checks=check(clean(body)))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def memo_save(memo_id, title, body, rev=0):
    me = C.require_user()
    b, title = clean(body), C.text(title, TITLE_MAX)
    if not title and not any(v for k, v in b.items() if k != "day"):
        return C.fail("There is nothing to save yet.")
    me["last_seen"] = C.now()
    r = _mine(me, memo_id) if memo_id else None
    if memo_id and r is None:
        return C.fail("That memo doesn't exist any more. Copy your text before you leave this page.")
    copied = False
    if r is not None and int(r["rev"] or 0) != C.whole(rev, 0, 10 ** 6, -1):
        r, copied = None, True
        title = C.text((title or "Untitled memo")[:TITLE_MAX - 14] + " (second copy)", TITLE_MAX)
    if r is None:
        if len(app_tables.memos.search(user=me)) >= MAX_MEMOS and not copied:
            return C.fail("You have %d memos already. Delete one you no longer need." % MAX_MEMOS)
        r = app_tables.memos.add_row(user=me, title=title or "Untitled memo", body=b, rev=1, created=C.now(), updated=C.now())
    else:
        r.update(title=title or "Untitled memo", body=b, rev=int(r["rev"] or 0) + 1, updated=C.now())
    v = _view(r)
    return C.ok(memo=v, checks=check(v), copied=copied)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def memo_delete(memo_id):
    me = C.require_user()
    r = _mine(me, memo_id)
    if r is None:
        return C.fail("That memo doesn't exist, or it isn't yours.")
    r.delete()
    return C.ok()


@anvil.server.callable(require_user=True)
def memo_file(memo_id, form):
    """The saved memo as a Word document ("docx") or as plain text."""
    me = C.require_user()
    r = _mine(me, memo_id)
    if r is None:
        return C.fail("Save the memo first.")
    m = _view(r)
    head = [x for x in ("To: " + m["to"] if m["to"] else "", "From: " + m["sender"] if m["sender"] else "", "Date: " + m["day"] if m["day"] else "") if x]
    blocks = [("title", m["title"])] + [("small", " · ".join(head))] * bool(head)
    for name, key in (("Decision", "decision"), ("Why", "why")):
        if m[key]:
            blocks += [("h", name), ("p", m[key])]
    if m["options"]:
        blocks.append(("h", "Options we looked at"))
        for o in m["options"]:
            parts = [o["name"] or "Option", "for: " + o["good"] if o["good"] else "", "against: " + o["bad"] if o["bad"] else ""]
            blocks.append(("li", "; ".join(p.rstrip(".") for p in parts if p) + "."))
    for name, key in (("Biggest risk", "risk"), ("We stop if", "stop"), ("What I ask of you", "ask")):
        if m[key]:
            blocks += [("h", name), ("p", m[key])]
    if form == "docx":
        return C.ok(file=Files.docx(m["title"], blocks))
    text = "\n".join(("\n" if s == "h" else "") + ("- " if s == "li" else "") + (t.upper() if s == "title" else t) for s, t in blocks)
    return C.ok(file=Files.plain(m["title"], text))
