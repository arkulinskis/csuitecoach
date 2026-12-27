"""Read the numbers (2026-12-27): an income statement and one question: what would worry you?

No multiple choice: the member writes the worry in their own words and marks up to three lines of the statement that show it.
Only then do the answer, the sums behind it and the question to ask come back, and the member rates themselves.

The statements come from content_numbers.py. Subtotals are worked out here (table), and SIGNALS are the tests a careful reader would do.
reveal() shows the sums of the signals that fired, so the explanation is always the statement's own arithmetic.
Members: table number_runs (user, drill, text, picks, hit, rating, created). Visitors may do the free ones; nothing about them is saved.
"""
import re

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import common as C
from . import Curriculum as K
from . import Lifetime
from .content_numbers import DRILLS

BY_ID = {d["id"]: d for d in DRILLS}
TEXT_MIN, TEXT_MAX, MAX_PICKS = 20, 1200, 3
RATINGS = ("saw", "partly", "missed")


# ------------------------------------------------------------------------------------------- the sums
def table(d):
    """{row key: [figures]} with every formula worked out."""
    v = {}
    for key, _label, x in list(d["rows"]) + list(d["below"]):
        if isinstance(x, str):
            total = [0] * len(d["periods"])
            for sign, name in re.findall(r"([+-]?)(\w+)", x.lstrip("=")):
                total = [a - b if sign == "-" else a + b for a, b in zip(total, v[name])]
            v[key] = total
        else:
            v[key] = list(x)
    return v


def _pct(a, b):
    return 100.0 * (b - a) / a if a else 0.0


def _n(x):
    return ("-" if x < 0 else "") + "{:,}".format(abs(int(round(x))))


def _span(d):
    return d["periods"][0], d["periods"][-1]


def signals(d):
    """[(name, sentence with the sums)]: every warning the figures give. First year against last year; the limits are the ones in the code."""
    v, (y0, y1) = table(d), _span(d)
    rev0, rev1 = v["rev"][0], v["rev"][-1]
    out = []

    def add(name, text):
        out.append((name, text))
    gm = [100.0 * g / r for g, r in zip(v["gp"], v["rev"])]
    if gm[-1] <= gm[0] - 3:
        add("margin", "Gross profit is %.1f%% of revenue in %s and was %.1f%% in %s. Revenue grew by %.0f%%, net profit went from %s to %s."
            % (gm[-1], y1, gm[0], y0, _pct(rev0, rev1), _n(v["net"][0]), _n(v["net"][-1])))
    if "rec" in v:
        d0, d1 = 365.0 * v["rec"][0] / rev0, 365.0 * v["rec"][-1] / rev1
        if d1 >= 1.25 * d0:
            add("receivables", "Customers owe %s on revenue of %s. That is %.0f days of sales, up from %.0f days in %s." % (_n(v["rec"][-1]), _n(rev1), d1, d0, y0))
    if "inv" in v:
        d0, d1 = 365.0 * v["inv"][0] / v["cogs"][0], 365.0 * v["inv"][-1] / v["cogs"][-1]
        if d1 >= 1.25 * d0:
            add("inventory", "Stock of %s against yearly cost of goods of %s is %.0f days, up from %.0f days in %s. Revenue grew by %.0f%%." % (
                _n(v["inv"][-1]), _n(v["cogs"][-1]), d1, d0, y0, _pct(rev0, rev1)))
    if v["net"][-1] > 0 and v["ocf"][-1] < 0.5 * v["net"][-1]:
        add("cash", "Net profit in %s is %s, but cash from operations is %s." % (y1, _n(v["net"][-1]), _n(v["ocf"][-1])))
    other = v.get("other", [0])[-1]
    if other > 0 and other >= 0.4 * v["pbt"][-1]:
        add("oneoff", "Profit before tax is %s, and other income alone is %s. Without that line it is %s. Revenue went from %s to %s since %s." % (
            _n(v["pbt"][-1]), _n(other), _n(v["pbt"][-1] - other), _n(rev0), _n(rev1), y0))
    c0, c1 = 1.0 * v["op"][0] / v["int"][0], 1.0 * v["op"][-1] / v["int"][-1]
    if c1 < 2:
        add("cover", "Operating profit of %s divided by interest of %s is %.1f. In %s it was %.1f. Interest went up from %s." % (_n(v["op"][-1]), _n(v["int"][-1]), c1, y0, c0, _n(v["int"][0])))
    # what was really spent on development: charged to the year + put on the balance sheet
    rd_total0, rd_total1 = [(v["rd"][i] + v.get("capdev", [0] * len(v["rd"]))[i]) if "rd" in v else 0 for i in (0, -1)]
    if rd_total0 and rd_total1 <= 0.75 * rd_total0:
        add("cutfuture", "Product development fell from %s to %s, by %s. Operating profit rose from %s to %s, by %s." % (
            _n(rd_total0), _n(rd_total1), _n(rd_total0 - rd_total1), _n(v["op"][0]), _n(v["op"][-1]), _n(v["op"][-1] - v["op"][0])))
    if "units" in v:
        u0, u1 = 1.0 * rev0 / v["units"][0], 1.0 * rev1 / v["units"][-1]
        if u1 <= 0.9 * u0:
            add("perunit", "Revenue of %s divided by %s is %s for each %s. In %s it was %s. That is %.0f%% less." % (
                _n(rev1), _n(v["units"][-1]), _n(u1), d["unit_name"], y0, _n(u0), -_pct(u0, u1)))
    if "capdev" in v and v["capdev"][-1] >= 1.5 * v["capdev"][0] and v["capdev"][-1] >= 0.5 * v["op"][-1]:
        add("capitalised", "Operating profit is %s. %s of development is not in it, up from %s in %s. Charged to this year, operating profit would be %s." % (
            _n(v["op"][-1]), _n(v["capdev"][-1]), _n(v["capdev"][0]), y0, _n(v["op"][-1] - v["capdev"][-1])))
    if "deferred" in v and v["deferred"][-1] <= 0.85 * v["deferred"][-2] and rev1 > v["rev"][-2]:
        add("deferred", "Customers had paid %s for the coming year at the end of %s. At the end of %s it was %s: %.0f%% less, while revenue grew by %.0f%%." % (
            _n(v["deferred"][-2]), d["periods"][-2], y1, _n(v["deferred"][-1]), -_pct(v["deferred"][-2], v["deferred"][-1]), _pct(v["rev"][-2], rev1)))
    if "largest" in v and v["largest"][-1] >= 0.35 * rev1:
        add("concentration", "The largest customer brings %s of %s: %.0f%%. In %s it was %.0f%%. Everyone else together went from %s to %s." % (
            _n(v["largest"][-1]), _n(rev1), 100.0 * v["largest"][-1] / rev1, y0, 100.0 * v["largest"][0] / rev0, _n(rev0 - v["largest"][0]), _n(rev1 - v["largest"][-1])))
    if "volume" in v and v["volume"][-1] <= 0.9 * v["volume"][0] and rev1 >= rev0:
        add("volume", "Packs sold fell from %s to %s thousand, by %.0f%%. The average price of a pack went from %.2f to %.2f dollars, which is %.0f%% more." % (
            _n(v["volume"][0]), _n(v["volume"][-1]), -_pct(v["volume"][0], v["volume"][-1]), 1.0 * rev0 / v["volume"][0], 1.0 * rev1 / v["volume"][-1],
            _pct(1.0 * rev0 / v["volume"][0], 1.0 * rev1 / v["volume"][-1])))
    if not out and "oneoff" in v and v["oneoff"][-1] > 0:
        before = v["op"][-1] + v["oneoff"][-1]
        add("calm", "Operating profit is %s after a one-time cost of %s. Without it: %s, against %s the year before. Gross profit is %.1f%% of revenue, and was %.1f%% in %s. Cash from operations is %s." % (
            _n(v["op"][-1]), _n(v["oneoff"][-1]), _n(before), _n(v["op"][-2]), gm[-1], gm[0], y0, _n(v["ocf"][-1])))
    return out


def rows_of(d):
    v, out = table(d), []
    for part, rows in (("rows", d["rows"]), ("below", d["below"])):
        for key, label, x in rows:
            out.append({"key": key, "label": label, "values": [_n(n) for n in v[key]], "sum": isinstance(x, str), "below": part == "below"})
    return out


def brief(d):
    return {"id": d["id"], "title": d["title"], "company": d["company"], "what": d["what"], "free": d["free"]}


def sheet(d):
    """What anyone may see before answering: the statement, never the worry."""
    return dict(brief(d), unit=d["unit"], periods=d["periods"], rows=rows_of(d), max_picks=MAX_PICKS, minimum=TEXT_MIN)


def reveal(d, picks):
    m = K.MODULES[d["study"]]
    names = {r["key"]: r["label"] for r in rows_of(d)}
    return {"seen": d["seen"], "worry": d["worry"], "sums": [s[1] for s in signals(d)], "ask": d["ask"], "innocent": d["innocent"], "key": list(d["key"]),
            "key_names": [names[k] for k in d["key"]], "hit": hit_of(d, picks), "calm": d["signal"] == "calm", "study": {"id": m["id"], "title": m["title"]}}


def hit_of(d, picks):
    return any(p in d["key"] for p in picks)


def clean_picks(d, picks):
    known = [r[0] for r in d["rows"]] + [r[0] for r in d["below"]]
    want = [p for p in picks if isinstance(p, str)] if isinstance(picks, (list, tuple)) else []
    return [k for k in known if k in want][:MAX_PICKS]


# ------------------------------------------------------------------------------------------- callables
def locked(d, user):
    if d["free"]:
        return None
    if user is None:
        return "account"
    return None if Lifetime.unlocked(user, was_free=True) else "lifetime"


def _drill(did):
    return BY_ID.get(did) if isinstance(did, str) else None


def _refuse(d, why):
    return dict(C.fail("Create a free account to open this one." if why == "account" else Lifetime.LOCKED_MESSAGE), locked=why, item=brief(d))


@anvil.server.callable
def numbers_list():
    """Public: the twelve statements and, for a member, how each went."""
    me = C.me()
    mine = {}
    if me is not None:
        for r in app_tables.number_runs.search(tables.order_by("created", ascending=True), user=me):
            mine[r["drill"]] = {"rating": r["rating"], "hit": bool(r["hit"])}
    return C.ok(items=[dict(brief(d), locked=locked(d, me), mine=mine.get(d["id"])) for d in DRILLS], signed_in=me is not None)


@anvil.server.callable
def numbers_open(drill_id):
    d = _drill(drill_id)
    if d is None:
        return C.fail("That statement doesn't exist.")
    why = locked(d, C.me())
    if why:
        return _refuse(d, why)
    ids = [x["id"] for x in DRILLS]
    i = ids.index(d["id"])
    return C.ok(sheet=sheet(d), n=i + 1, all=len(ids), next=ids[i + 1] if i + 1 < len(ids) else None)


@anvil.server.callable
def numbers_check(drill_id, text, picks):
    """The answer, once a worry is written. A member's is saved; a visitor's is not."""
    d = _drill(drill_id)
    if d is None:
        return C.fail("That statement doesn't exist.")
    me = C.me()
    why = locked(d, me)
    if why:
        return _refuse(d, why)
    text = C.text(text, TEXT_MAX, multiline=True)
    if len(text) < TEXT_MIN:
        return C.fail("Say what worries you in a sentence first: at least %d characters." % TEXT_MIN)
    if C.rate_limited("numbers", 60, 3600):
        return C.fail("That's a lot of statements in one hour. Take a break and come back.")
    mine = clean_picks(d, picks)
    run = None
    if me is not None:
        run = app_tables.number_runs.add_row(user=me, drill=d["id"], text=text, picks=mine, hit=hit_of(d, mine), rating=None, created=C.now(), is_demo=False)
    return C.ok(answer=reveal(d, mine), run=run.get_id() if run is not None else None)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def numbers_rate(run_id, rating, client_day=None):
    """The member's own mark, once for each try."""
    from . import Learning
    me = C.require_user()
    r = C.row_by_id(app_tables.number_runs, run_id)
    if r is None or r["user"] != me:
        return C.fail("That answer isn't yours.")
    if rating not in RATINGS:
        return C.fail("Pick one of the three.")
    first = r["rating"] is None
    r["rating"] = rating
    if first:
        Learning.add_xp(me, 10, Learning.today(client_day))
    return C.ok()
