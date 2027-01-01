"""Server tests against the strict mock of Anvil (tools/testing/mock).

    python tools/testing/test_server.py          -> prints ALL OK, or the first failure

call(name, ...) runs a server function the way the browser does: by name, with require_user enforced,
and the reply must be JSON (a datetime or a row in a reply fails here, like it would break the page).
Add tests for every new server function: the happy path, bad input, and someone who isn't allowed.
"""
import datetime as dt
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
_tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(PROJECT / "server_code", _tmp / "app")
(_tmp / "app" / "__init__.py").write_text("")
os.environ["ANVIL_APP_YAML"] = str(PROJECT / "anvil.yaml")  # the mock's tables follow the app's own schema
sys.path[:0] = [str(HERE / "mock"), str(_tmp)]
import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402

M = {p.stem: importlib.import_module("app." + p.stem) for p in sorted((PROJECT / "server_code").glob("*.py"))}
now = dt.datetime.now(dt.timezone.utc)


def call(name, *args):
    r = anvil.server.call(name, *args)
    json.dumps(r)  # strict: must be JSON-able
    return r


def as_user(row):
    anvil.users.CURRENT[0] = row
    anvil.server.session.use(row.get_id() if row is not None else None)


def denied(name, *args):
    try:
        call(name, *args)
    except anvil.server.PermissionDenied:
        return True
    return False


def ok(r, msg=""):
    assert isinstance(r, dict) and r.get("ok"), (msg, r)
    return r


def bad(r, msg=""):
    assert isinstance(r, dict) and r.get("ok") is False and r.get("error"), (msg, r)
    return r


def person(email, name=None, **kw):
    return T.users.add_row(email=email, enabled=True, signed_up=now, display_name=name, **kw)


# ---------------------------------------------------------------------------------- accounts
admin = person("admin@example.com", "The Admin")
ana = person("ana@example.com", "Ana")
bob = person("bob@example.com")

as_user(None)
assert call("get_me") is None
assert denied("update_profile", "X")
as_user(admin)
assert call("get_me")["is_admin"] is True, "ADMIN_EMAILS become admins on first sign-in"
as_user(ana)
me = call("get_me")
assert me["name"] == "Ana" and me["is_admin"] is False
assert ana["last_seen"] is not None
as_user(bob)
assert call("get_me")["name"] == "", "a name is never made from an email address"
bad(call("update_profile", " x "))
assert ok(call("update_profile", "  Bob   Stone "))["me"]["name"] == "Bob Stone"

# ---------------------------------------------------------------------------------- feedback
as_user(None)
bad(call("submit_feedback", "bug", "hi"))
ok(call("submit_feedback", "bug", "The button is broken", "guest@example.com", {"page": "#home", "evil": "x" * 9999}))
fb = T.feedback.search()[0]
assert fb["name"] == "Guest" and fb["email"] == "guest@example.com" and "evil" not in fb["context"] and fb["status"] == "new"
for i in range(4):
    ok(call("submit_feedback", "idea", "Idea number %d" % i))
bad(call("submit_feedback", "idea", "One too many this hour"), "rate limit")
as_user(ana)
ok(call("submit_feedback", "nonsense-kind", "Signed-in feedback"))
assert T.feedback.get(message="Signed-in feedback")["kind"] == "other"
assert denied("list_feedback")
as_user(admin)
lst = call("list_feedback")
assert lst["counts"]["new"] == 6 and len(lst["items"]) == 6
fid = lst["items"][0]["id"]
ok(call("set_feedback_status", fid, "done", "Fixed it"))
assert call("list_feedback", "done")["items"][0]["note"] == "Fixed it"
bad(call("set_feedback_status", fid, "weird"))
bad(call("set_feedback_status", "nope", "done"))
ok(call("delete_feedback", fid))
assert len(call("list_feedback")["items"]) == 5

# ---------------------------------------------------------------------------------- admin
as_user(ana)
for fn, args in [("admin_overview", ()), ("list_users", ()), ("set_admin", (bob.get_id(), True)), ("demo_load", ()), ("demo_remove", ())]:
    assert denied(fn, *args), fn
as_user(admin)
ov = call("admin_overview")
assert ov["users"] == 3 and ov["admins"] == 1 and ov["feedback_new"] == 5 and ov["learners"] == 0
assert len(call("list_users")["users"]) == 3 and len(call("list_users", "bob")["users"]) == 1
ok(call("set_admin", bob.get_id(), True))
assert bob["is_admin"] is True
bad(call("set_admin", admin.get_id(), False), "can't remove your own admin")
ok(call("set_enabled", bob.get_id(), False))
assert bob["enabled"] is False
bad(call("set_enabled", admin.get_id(), False))
ok(call("set_enabled", bob.get_id(), True))
ok(call("set_admin", bob.get_id(), False))
assert bob["is_admin"] is False

# ---------------------------------------------------------------------------------- demo data
K = M["Curriculum"]
as_user(None)
hon = call("get_honour_roll")
assert M["DemoData"].state() == "loaded", "demo loads on first visit"
assert len(hon["items"]) == 5 and all(i["demo"] for i in hon["items"])
as_user(admin)
ok(call("demo_remove"))
assert M["DemoData"].state() == "removed" and not T.users.search(is_demo=True) and not T.credentials.search()
as_user(None)
call("get_honour_roll")
assert M["DemoData"].state() == "removed", "removed demo data doesn't come back by itself"
as_user(admin)
ok(call("demo_load"))
n_creds = len(T.credentials.search())
ok(call("demo_load"))
assert len(T.credentials.search()) == n_creds, "reloading replaces the demo instead of doubling it"
assert call("get_credential", M["DemoData"].FELLOW_CODE)["title"] == "Fellowship of the Institute"

# ---------------------------------------------------------------------------------- curriculum (public)
assert len(K.TRACKS) == 11 and len(K.MODULES) == 43
for mid, m in K.MODULES.items():
    assert len(m["cards"]) >= 6 and len(m["advice"]) >= 4 and len(m["challenge"]["rubric"]) >= 4, mid
    ex = m["example"]  # every module has a worked example (2026-11-28)
    assert ex and ex["title"] and ex["setup"] and len(ex["steps"]) >= 4 and ex["result"], mid
    assert all(c in M["content_cases"].CASE_BY_ID for c in m["cases"]), mid
    assert m["photo"] and m["challenge"]["photo"], mid
for t in K.TRACKS:
    assert len(t["capstone"]["rubric"]) >= 4 and t["photo"]
assert len(set(K.CHALLENGES)) == 43 + 11
assert len(K.ITEMS) >= 480 and len(M["content_cases"].CASES) == 47
as_user(None)
cat = call("get_catalog")
assert len(cat["tracks"]) == 11 and "status" not in cat["tracks"][0] and cat["totals"]["items"] == len(K.ITEMS)
tr = ok(call("get_track", "cfo"))["track"]
assert tr["code"] == "CFO" and len(tr["modules"]) == 3 and "status" not in tr
bad(call("get_track", "nope"))
mod = ok(call("get_module", "core-decide"))["module"]
assert mod["briefing"] and mod["sources"] and mod["next"]["id"] == "core-direction" and "status" not in mod
assert mod["example"]["steps"] and mod["cards"] == 8 and mod["advice"] == 4
assert ok(call("get_track", "finance"))["track"]["code"] == "FIN" and ok(call("get_track", "execution"))["track"]["code"] == "EXE"
assert ok(call("get_module", "fin-cash"))["module"]["example"]["title"]
assert ok(call("get_case", "carillion"))["case"]["modules"]
bad(call("get_module", "nope"))
cs = call("get_cases")["cases"]
assert len(cs) >= 20 and any(c["modules"] for c in cs)
case = ok(call("get_case", "tylenol"))["case"]
assert case["story"] and case["sources"] and case["next"]
bad(call("get_case", "nope"))
for fn, args in [("get_dashboard", ()), ("get_study", ("review",)), ("rate_item", ("core-decide:c1", True)), ("mark_read", ("core-decide",)),
                 ("get_challenge", ("ch-core-decide",)), ("submit_challenge", ("ch-core-decide", "x" * 50, [True])), ("get_exam", ("core",)),
                 ("submit_exam", ("x", {}, "y", [], True)), ("my_credentials", ()), ("admin_credentials", ()), ("admin_set_revoked", ("x", True))]:
    assert denied(fn, *args), fn
nf = call("get_credential", "CSC-NOPE-0000-AAAAAA")
assert nf["found"] is False

# ---------------------------------------------------------------------------------- learning
as_user(ana)
today = dt.date.today().isoformat()
d = call("get_dashboard", today)
assert d["due"] == 0 and d["next"]["id"] == "core-decide" and d["me"]["rank"]["rank"] == "Analyst" and len(d["tracks"]) == 11
assert len(d["honour"]) >= 1 and d["case"]["id"]
st = ok(call("get_study", "core-decide", today))
assert len(st["items"]) == len(K.module_items("core-decide")) and all(i["box"] is None for i in st["items"])
assert any(i["kind"] == "advice" and "sound" in i for i in st["items"])
bad(call("get_study", "nope"))
bad(call("rate_item", "nope:c1", True))
r1 = ok(call("rate_item", "core-decide:c1", True, today))
assert r1["box"] == 1 and r1["due"] > today and not r1["module_completed"]
r2 = ok(call("rate_item", "core-decide:c2", False, today))
assert r2["box"] == 0 and r2["due"] == today
assert ok(call("get_study", "review", today))["items"][0]["id"] == "core-decide:c2", "a missed card is due today"
ok(call("rate_item", "core-decide:c1", False, today))
assert T.card_state.get(user=ana, item="core-decide:c1")["lapses"] == 1
bad(call("mark_read", "nope"))
assert ok(call("mark_read", "core-decide", today))["first"] is True
assert ok(call("mark_read", "core-decide", today))["first"] is False
ch = ok(call("get_challenge", "ch-core-decide"))
assert ch["challenge"]["rubric_count"] and ch["best"] == 0 and ch["module"]["id"] == "core-decide"
assert "model" not in ch["challenge"] and "rubric" not in ch["challenge"], "no model answer before the member writes"
rv = ok(call("reveal_challenge", "ch-core-decide"))
assert rv["model"] and rv["rubric"]
bad(call("reveal_challenge", "cap-core"), "capstones are only in exams")
bad(call("get_challenge", "cap-core"), "capstones are only in exams")
bad(call("submit_challenge", "ch-core-decide", "too short", [True]))
low = ok(call("submit_challenge", "ch-core-decide", "I would delegate the pricing test and slow down the acquisition.", [True, False, False, False, False], today))
assert low["score"] == 20 and not low["passed"]
hi = ok(call("submit_challenge", "ch-core-decide", "Pricing test delegated this week; acquisition gets diligence and a board date; commissions wait.", [True, True, True, True, "yes"], today))
assert hi["score"] == 100 and hi["passed"] and not hi["module_completed"], "cards are not all learned yet"
for item in K.module_items("core-decide"):
    last = ok(call("rate_item", item, True, today))
assert last["module_completed"] and last["module_title"]
assert T.module_progress.get(user=ana, module="core-decide")["completed_at"] is not None
assert ana["xp"] > 0 and ana["streak"] == 1
assert call("get_me")["xp"] == ana["xp"]
d = call("get_dashboard", today)
assert d["modules_done"] == 1 and d["next"]["id"] == "core-direction"
assert ok(call("get_module", "core-decide"))["module"]["status"]["complete"]
assert ok(call("get_track", "core"))["track"]["status"]["modules_done"] == 1
assert call("get_dashboard", "1999-01-01")["me"]["xp"] == ana["xp"], "a silly client date falls back to UTC"
as_user(bob)
assert call("get_dashboard", today)["modules_done"] == 0, "progress is per person"

# ---------------------------------------------------------------------------------- exams + credentials
as_user(ana)
locked = ok(call("get_exam", "core"))
assert locked["state"] == "locked" and len(locked["missing"]) == 5
bad(call("get_exam", "nope"))
# complete every Foundations module the quick way (read + challenge + learn all)
for mid in K.TRACK_BY_ID["core"]["modules"]:
    ok(call("mark_read", mid, today))
    ok(call("submit_challenge", K.MODULES[mid]["challenge"]["id"], "A considered answer that covers the main points well.", [True] * 6, today))
    for item in K.module_items(mid):
        ok(call("rate_item", item, True, today))
ex = ok(call("get_exam", "core"))
assert ex["state"] == "ready" and len(ex["items"]) == K.EXAM_ITEMS and ex["capstone"]["rubric_count"]
assert "model" not in ex["capstone"] and "rubric" not in ex["capstone"], "get_exam must not send the model answer"
assert K.TRACK_BY_ID["core"]["capstone"]["model"] not in json.dumps(ex), "the capstone model answer leaked"
assert ok(call("get_exam", "core"))["exam_id"] == ex["exam_id"], "an open exam is reused"
ratings = {i["id"]: True for i in ex["items"]}
as_user(bob)
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, True), "someone else's exam")
as_user(ana)
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, False), "honour code")
bad(call("submit_exam", ex["exam_id"], {}, "x" * 100, [True] * 5, True), "every item rated")
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, True), "the answer must be locked first")
bad(call("lock_exam_answer", ex["exam_id"], "short"), "scenario answer")
as_user(bob)
bad(call("lock_exam_answer", ex["exam_id"], "x" * 100), "someone else's exam")
as_user(ana)
lk = ok(call("lock_exam_answer", ex["exam_id"], "My plan for the first ninety days covers safety, guidance, the product line and the team." * 2))
assert lk["model"] and lk["rubric"]
assert ok(call("lock_exam_answer", ex["exam_id"], "A different answer written after seeing the model answer." * 3))["answer"] == lk["answer"], "locked"
assert ok(call("get_exam", "core"))["capstone"]["model"], "a reload after locking shows the criteria again"
half = dict(ratings)
for k in list(half)[:4]:
    half[k] = False
res = ok(call("submit_exam", ex["exam_id"], half, "My plan for the first ninety days covers safety, guidance, the product line and the team." * 2, [True] * 5, True, today))
assert not res["passed"] and res["drill"] == 67 and res["code"] is None
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, True), "already submitted")
assert ok(call("get_exam", "core"))["state"] == "cooldown"
assert T.card_state.get(user=ana, item=list(half)[0])["box"] == 0, "missed exam items go back to box 0"
for r in T.exams.search(user=ana):  # pretend the cooldown has passed
    r["finished"] = r["finished"] - dt.timedelta(hours=1)
ex2 = ok(call("get_exam", "core"))
assert ex2["state"] == "ready" and ex2["exam_id"] != ex["exam_id"]
ok(call("lock_exam_answer", ex2["exam_id"], "A complete answer to the capstone scenario with priorities and order." * 2))
res = ok(call("submit_exam", ex2["exam_id"], {i["id"]: True for i in ex2["items"]}, "A complete answer to the capstone scenario with priorities and order." * 2, [True] * 5, True, today))
assert res["passed"] and res["code"].startswith("CSC-EXF-") and res["fellow"] is None
assert ok(call("get_exam", "core"))["state"] == "certified"
mine = call("my_credentials")
assert len(mine["items"]) == 1 and mine["fellow"]["core"] and not mine["fellow"]["have"]
pub = call("get_credential", res["code"].lower())
assert pub["found"] and pub["holder"] == "Ana" and pub["status"] == "valid" and pub["mine"] and pub["modules"]
assert "email" not in pub
as_user(None)
assert call("get_credential", res["code"])["mine"] is False
# Fellowship: core + two role certificates
for track in ("cfo", "coo"):
    Ex = M["Exams"]
    Ex.issue(ana, track, 90)
assert Ex.maybe_fellow(ana) is not None and K.user_credentials(ana).get("fellow")
assert Ex.maybe_fellow(ana) is None, "only one fellowship"
# honour roll is opt-in
as_user(ana)
assert all(i["name"] != "Ana" for i in call("get_honour_roll")["items"])
me2 = ok(call("update_profile", "Ana Lima", "VP Finance", True))["me"]
assert me2["title"] == "VP Finance" and me2["honour_roll"]
assert any(i["name"] == "Ana" for i in call("get_honour_roll")["items"]), "holder name is kept as issued"
# admin: list and revoke
as_user(ana)
assert denied("admin_credentials")
as_user(admin)
lst = call("admin_credentials", "ana")
assert lst["total"] >= 4 and lst["items"][0]["email"] == "ana@example.com"
ok(call("admin_set_revoked", res["code"], True))
assert call("get_credential", res["code"])["status"] == "revoked"
bad(call("admin_set_revoked", "nope", True))
ok(call("admin_set_revoked", res["code"], False))
ov = call("admin_overview")
assert ov["credentials"] >= 4 and ov["attempts"] >= 7 and ov["exams"] == 2 and ov["modules_done"] == 6

# ---------------------------------------------------------------------------------- team plan
import anvil.email  # noqa: E402
boss = person("boss@corp.example", "Bea Boss")
lea = person("lea@corp.example", "Lea Lead")
eve = person("eve@example.com", "Eve")
as_user(None)
assert denied("get_team") and denied("create_team", "X") and denied("accept_invite", "x" * 20)
as_user(boss)
g = call("get_team")
assert g["managed"] is None and g["membership"] is None and len(g["catalog"]) == len(M["Curriculum"].TRACKS)
bad(call("create_team", " "))
bad(call("invite_people", "Lea, lea@corp.example", ["core"]), "no team yet")
t = ok(call("create_team", "Northwind leaders", ["core", "nope"]))["team"]
assert t["tracks"] == ["core"] and t["members"] == []
bad(call("create_team", "Second"), "one team per manager")
bad(call("invite_people", "Lea, lea@corp.example", []), "programs needed")
bad(call("invite_people", "nobody here", ["core"]), "no valid email")
n0 = len(anvil.email.OUTBOX)
r = ok(call("invite_people", "Lea Lead, LEA@corp.example\nRay <ray@corp.example>\nnot-an-email\nsam@corp.example", ["core", "cfo"], True))
assert [m["email"] for m in r["made"]] == ["lea@corp.example", "ray@corp.example", "sam@corp.example"], r["made"]
assert r["made"][1]["name"] == "Ray" and r["made"][2]["name"] == "" and r["bad"] == ["not-an-email"]
assert r["sent"] == 3 and len(anvil.email.OUTBOX) == n0 + 3 and "#join/" in anvil.email.OUTBOX[-1]["text"]
assert "boss@corp.example" not in json.dumps(anvil.email.OUTBOX[-1]), "the manager's email isn't in the invite"
r2 = ok(call("invite_people", "lea@corp.example", ["core"], False))
assert r2["made"] == [] and r2["skipped"] == ["lea@corp.example"]
tv = r2["team"]
assert tv["stats"]["invited"] == 3 and tv["stats"]["active"] == 0
lea_row = next(m for m in tv["members"] if m["email"] == "lea@corp.example")
token = lea_row["link"].split("#join/")[1]
# the invite page is public and leaks no emails
as_user(None)
inv = call("get_invite", token)
assert inv["found"] and inv["team"] == "Northwind leaders" and inv["manager"] == "Bea Boss" and not inv["signed_in"]
assert [x["id"] for x in inv["tracks"]] == ["core", "cfo"] and "@" not in json.dumps(inv)
assert call("get_invite", "nope")["found"] is False and call("get_invite", None)["found"] is False
# someone else can't manage the team
as_user(eve)
assert call("get_team")["managed"] is None
bad(call("remove_member", lea_row["id"]))
bad(call("set_member_tracks", lea_row["id"], ["core"]))
bad(call("resend_invite", lea_row["id"]))
# Lea joins
as_user(lea)
j = ok(call("accept_invite", token))
assert j["team"] == "Northwind leaders" and not j["already"]
assert ok(call("accept_invite", token))["already"]
mem = call("get_team")["membership"]
assert mem["team"] == "Northwind leaders" and mem["manager"] == "Bea Boss"
assert call("get_dashboard", now.date().isoformat())["team"]["tracks"] == ["core", "cfo"]
assert call("get_invite", token)["mine"]
as_user(eve)
bad(call("accept_invite", token), "a used invite can't be reused")
assert call("get_invite", token)["used"]
# the manager sees progress, not answers
as_user(boss)
tv = call("get_team")["managed"]
lv = next(m for m in tv["members"] if m["email"] == "lea@corp.example")
assert lv["status"] == "active" and lv["display_name"] == "Lea Lead" and len(lv["tracks"]) == 2 and "link" not in lv
assert "answer" not in json.dumps(lv) and tv["stats"]["active"] == 1
ok(call("set_member_tracks", lv["id"], ["cfo", "core", "x"]))
assert [x["id"] for x in call("get_team")["managed"]["members"][0]["tracks"]] == ["core", "cfo"]
bad(call("set_member_tracks", lv["id"], []))
ray = next(m for m in tv["members"] if m["email"] == "ray@corp.example")
ok(call("resend_invite", ray["id"]))
ok(call("remove_member", ray["id"]))
assert call("get_invite", ray["link"].split("#join/")[1])["found"] is False, "a cancelled invite stops working"
# one team at a time: Lea joins another team and leaves the first
as_user(eve)
ok(call("create_team", "Eve Co"))
e_tok = ok(call("invite_people", "Lea, lea@corp.example", ["ceo"], False))["made"][0]["link"].split("#join/")[1]
as_user(lea)
assert call("get_invite", e_tok)["other_team"] == "Northwind leaders"
ok(call("accept_invite", e_tok))
assert call("get_team")["membership"]["team"] == "Eve Co"
as_user(boss)
assert next(m for m in call("get_team")["managed"]["members"] if m["email"] == "lea@corp.example")["status"] == "left"
as_user(lea)
ok(call("leave_team"))
assert call("get_team")["membership"] is None and call("get_dashboard", now.date().isoformat())["team"] is None
bad(call("leave_team"))
as_user(admin)
assert call("admin_overview")["teams"]["teams"] == 2
as_user(boss)
ok(call("update_team", "Northwind exec team"))
bad(call("update_team", ""))
ok(call("delete_team"))
assert call("get_team")["managed"] is None and len(T.teams.search(owner=boss)) == 0

# ---------------------------------------------------------------------------------- Boardroom Call, second opinions, 90 days
as_user(None)
mon = dt.date(2026, 11, 16)
assert K.call_for(mon) == K.call_for(mon + dt.timedelta(days=6)) != K.call_for(mon + dt.timedelta(days=7)), "a new call every Monday"
call_id = call("get_boardroom_call")["id"]
pv = ok(call("get_challenge_preview", call_id))
assert pv["allowed"] and pv["is_call"] and "model" not in pv["challenge"]
assert ok(call("get_challenge_preview", "ch-core-decide"))["allowed"], "module 1 is open to visitors"
m3 = [cid for cid in K.CALL_ROTATION if K.MODULES[K.CHALLENGES[cid]["module"]]["n"] == 3 and cid != call_id][0]
assert ok(call("get_challenge_preview", m3))["allowed"] is False
bad(call("reveal_challenge", m3), "visitors can't reveal locked challenges")
ok(call("reveal_challenge", call_id))
bad(call("get_challenge_preview", "cap-core"))
for fn, args in [("create_review_link", ("x",)), ("my_reviews", ("ch-core-decide",)), ("revoke_review", ("x",)),
                 ("start_transition", ("cfo", "turnaround", "external", "2026-11-20")), ("tick_step", ("b-expect", True)),
                 ("lock_exam_answer", ("x", "y"))]:
    assert denied(fn, *args), fn
att = [r for r in T.attempts.search(user=ana, challenge="ch-core-decide")][0]
as_user(bob)
bad(call("create_review_link", att.get_id()), "someone else's answer")
as_user(ana)
link = ok(call("create_review_link", att.get_id()))
as_user(None)
gr = call("get_review", link["token"])
assert gr["found"] and not gr["used"] and gr["owner"] == "Ana" and gr["challenge"]["rubric"] and "model" not in json.dumps(gr)
assert "@" not in json.dumps(gr), "no emails from a public callable"
bad(call("submit_review", link["token"], "", [True]), "a name is needed")
sv = ok(call("submit_review", link["token"], "Dana " * 30, [True, True, "x", 1, 0, True, True, True], "c" * 5000))
assert sv["model"] and sv["score"] == 80
bad(call("submit_review", link["token"], "Dana", [True]), "once per link")
assert call("get_review", link["token"])["used"]
rv_row = T.reviews.get(token=link["token"])
assert len(rv_row["reviewer"]) <= 60 and len(rv_row["comment"]) <= 1000 and len(rv_row["points"]) == len(K.CHALLENGES["ch-core-decide"]["rubric"])
as_user(ana)
mr = call("my_reviews", "ch-core-decide")
assert mr["items"][0]["score"] == 80 and mr["calibration"]["n"] == 1
link2 = ok(call("create_review_link", att.get_id()))
as_user(bob)
bad(call("revoke_review", link2["review"]["id"]))
as_user(ana)
ok(call("revoke_review", link2["review"]["id"]))
assert call("get_review", link2["token"])["found"] is False, "revoked links are not found"
assert call("get_dashboard", today)["calibration"]["n"] == 1
as_user(None)
for role in ["ceo", "cfo", "coo", "chro", "tech", "cmo"]:
    for sit in ["startup", "turnaround", "growth", "realign", "sustain"]:
        for org in ["internal", "external"]:
            weeks = ok(call("get_transition_plan", role, sit, org))["weeks"]
            assert len(weeks) == 13 and all(w["steps"] for w in weeks), (role, sit, org)
            for w in weeks:
                for stp in w["steps"]:
                    assert stp["why"] and stp["source"]["url"].startswith("https://"), stp["id"]
                    kind, _, ref = stp["link"].lstrip("#").partition("/")
                    assert (kind == "module" and ref in K.MODULES) or (kind == "cases" and ref in K.CASE_BY_ID), stp["link"]
bad(call("get_transition_plan", "cfo", "nope", "external"))
a = [x["id"] for w in call("get_transition_plan", "cfo", "turnaround", "external")["weeks"] for x in w["steps"]]
b = [x["id"] for w in call("get_transition_plan", "cmo", "sustain", "external")["weeks"] for x in w["steps"]]
assert a != b, "role and situation change the steps"
as_user(ana)
start = (dt.date.today() - dt.timedelta(days=15)).isoformat()
mine = ok(call("start_transition", "cfo", "turnaround", "external", start, today))["mine"]
assert mine["week"] == 3 and mine["this_week"] >= 1
bad(call("start_transition", "cfo", "turnaround", "external", "1990-01-01", today))
bad(call("tick_step", "cmo-mandate", True), "not in this plan")
assert "cfo-cash" in ok(call("tick_step", "cfo-cash", True, today))["mine"]["done"]
assert call("get_dashboard", today)["transition"]["week"] == 3
as_user(bob)
assert ok(call("my_transition"))["mine"] is None, "plans are per person"
as_user(ana)
assert ok(call("my_transition", today))["mine"]["done"] == ["cfo-cash"]

# ---------------------------------------------------------------------------------- Privacy & Terms
if "legal_server" in M:
    as_user(ana)
    st = call("legal_state")
    assert st["signedIn"] and st["accepted_version"] is None
    ok(call("legal_accept", st["version"], "signup"))
    assert ana["legal_source"] == "signup" and call("legal_state")["accepted_version"] == st["version"]

# ---------------------------------------------------------------------------------- the Boardroom, Monday moves, readiness (2026-12-26)
B, CB = M["Boardroom"], M["content_boardroom"]
LONG = "I would write down the conditions first and tell the chair before anyone else, then name who decides and by when."
good_ids = {m[0] for s in CB.SCENARIOS for rd in s["rounds"] for m in rd["moves"] if m[2]}
assert set(CB.MONDAY) <= good_ids and all(8 <= len(v) <= 300 for v in CB.MONDAY.values()), "every Monday text belongs to a sound point"
for sc in CB.SCENARIOS:
    seats, known = {s["id"] for s in sc["seats"]}, set()
    assert len(seats) == 6 and len(sc["rounds"]) == 5 and set(sc["endings"]) == set(B.ENDINGS), sc["id"]
    assert sc["company"], sc["id"]
    for rd in sc["rounds"]:
        assert rd["study"] in M["Curriculum"].MODULES, rd["study"]
        assert sum(1 for m in rd["moves"] if m[2]) == 4 and len(rd["moves"]) == 6, rd["id"]
        for b in rd["back"]:
            assert b[0] in known and set(b[3]) <= seats, b
        for m in rd["moves"]:
            assert m[0] not in known and set(m[3]) <= seats, m
            known.add(m[0])


def good_ids(sid, n):
    return [m[0] for m in B.BY_ID[sid]["rounds"][n]["moves"] if m[2]]


as_user(None)
r = ok(call("boardroom_list"))
assert len(r["items"]) == 4 and r["items"][0]["locked"] is None and r["items"][1]["locked"] == "account"
ex = ok(call("boardroom_example"))
assert len(ex["steps"]) == 6 and len(ex["steps"][0]["seats"]) == 6
r = ok(call("boardroom_open", "vote"))
assert r["state"]["phase"] == "write" and r["state"]["round"]["points"] == [], "no points before something is written"
assert B.BY_ID["vote"]["rounds"][0]["model"] not in json.dumps(r), "no model answer before something is written"
assert bad(call("boardroom_open", "crisis"))["locked"] == "account"
bad(call("boardroom_write", "vote", "too short", []))
bad(call("boardroom_rate", "vote", ["v-chair"], []))  # nothing to rate before writing
mine = []
for n in range(5):
    r = ok(call("boardroom_write", "vote", LONG, mine))
    assert r["state"]["phase"] == "rate" and len(r["state"]["round"]["points"]) == 6
    assert "good" not in r["state"]["round"]["points"][0], "the points come unmarked"
    bad(call("boardroom_write", "vote", LONG, r["rounds"]), "a committed answer can't be written again")
    r = ok(call("boardroom_rate", "vote", good_ids("vote", n), r["rounds"]))
    mine = r["rounds"]
assert r["state"]["done"] and r["state"]["ending"]["key"] == "carried" and r["state"]["ending"]["missed"] == []
visitor = mine
assert denied("boardroom_keep", "vote", visitor) and denied("boardroom_again", "vote") and denied("my_moves") and denied("readiness_profile")
as_user(ana)
assert ok(call("boardroom_keep", "vote", visitor))["saved"] is True
assert ok(call("boardroom_keep", "vote", visitor))["saved"] is False, "never replaces a run"
assert ok(call("boardroom_open", "vote"))["state"]["done"]
xp0 = ana["xp"] or 0
ok(call("boardroom_write", "crisis", LONG))
assert (ana["xp"] or 0) == xp0
r = ok(call("boardroom_rate", "crisis", [m[0] for m in B.BY_ID["crisis"]["rounds"][0]["moves"] if not m[2]], None, now.date().isoformat()))
assert (ana["xp"] or 0) == xp0 + B.ROUND_XP and r["state"]["round"]["n"] == 2 and r["state"]["past"][0]["traps"] == 2
assert ana["last_study"] is not None
assert B.clean_rounds(B.BY_ID["vote"], [{"r": "r9", "text": LONG, "ticks": []}, None]) == [] and B.clean_rounds(B.BY_ID["vote"], "x") == []
as_user(bob)
assert ok(call("boardroom_open", "crisis"))["state"]["past"] == [], "another member's run stays theirs"
bad(call("boardroom_open", "nope")), bad(call("boardroom_open", {"a": 1}))
# moves
r = ok(call("add_move", "Ask two directors what they would need to say yes", "The Acquisition Vote", "#boardroom/vote", now.date().isoformat()))
mv = r["move"]
assert mv["due"] == (now.date() + dt.timedelta(days=7)).isoformat() and not mv["ask"]
bad(call("add_move", "Ask two directors what they would need to say yes")), bad(call("add_move", "x"))
assert ok(call("add_move", "Write my two conditions down", "", "javascript:alert(1)"))["move"]["link"] == ""
as_user(ana)
bad(call("close_move", mv["id"], "done")), bad(call("remove_move", mv["id"]))
as_user(bob)
bad(call("close_move", mv["id"], "maybe"))
T.monday_moves.get_by_id(mv["id"])["due"] = now.date()
assert call("get_dashboard", now.date().isoformat())["moves"]["open"][0]["ask"] is True
r = ok(call("close_move", mv["id"], "partly", "Only one of them answered."))
assert r["past"][0]["note"] == "Only one of them answered." and len(r["open"]) == 1
# readiness: every module belongs to exactly one area
RD, KK = M["Readiness"], M["Curriculum"]
mods = [m for a in RD.AREAS for m in a[2]]
assert sorted(mods) == sorted(KK.MODULES) and len(mods) == len(set(mods)), set(KK.MODULES) ^ set(mods)
as_user(ana)
r = ok(call("readiness_profile"))
assert len(r["items"]) == 8 and next(i for i in r["items"] if i["key"] == "board")["facts"]
d = call("get_dashboard", now.date().isoformat())
assert d["boardroom"]["id"] == "crisis" and len(d["boardroom"]["seats"]) == 6 and d["readiness"]["items"]
# case pages
CP = M["CasePages"]
page = CP.case_html("https://example.com", CP.CASES[0])
assert CP.CASES[0]["title"] in page and "canonical" in page and len(M["seo_routes"].SEO["sitemap_extra"]) >= len(CP.CASES) + 1
assert "/case/tylenol" in M["seo_routes"].sitemap_xml("https://example.com")

# ---------------------------------------------------------------------------------- lifetime access: what stays free, what is checked
LT = M["Lifetime"]
real = LT.unlocked
LT.unlocked = lambda user, was_free=False: False
try:
    as_user(bob)
    assert ok(call("get_module", "core-decide"))["module"].get("locked") is None, "module 1 stays free"
    lk = ok(call("get_module", "core-board"))["module"]
    assert lk["locked"] and "briefing" not in lk
    for args in (("get_study", "core-board"), ("mark_read", "core-board"), ("rate_item", "core-board:c1", True), ("get_challenge", "ch-core-board"),
                 ("submit_challenge", "ch-core-board", LONG, [True]), ("reveal_challenge", "ch-core-board"), ("boardroom_open", "crisis"),
                 ("boardroom_write", "budget", LONG), ("boardroom_again", "hiring")):
        if args[1] != "ch-core-board" or KK.call_for(now.date()) != "ch-core-board":
            r = call(*args)
            assert r["ok"] is False and r["locked"] == "lifetime", (args, r)
    assert ok(call("get_exam", "core"))["state"] == "locked_pay"
    ok(call("boardroom_open", "vote")), ok(call("get_challenge", "ch-core-decide")), ok(call("get_study", "review"))
    assert [m["locked"] for m in ok(call("get_track", "core"))["track"]["modules"]] == [False] + [True] * 5
    as_user(None)
    assert len(call("get_cases")["cases"]) == len(CP.CASES), "the whole Casebook stays free"
finally:
    LT.unlocked = real

# ---------------------------------------------------------------------------------- round 2: the statements and the hostile director
NU, HO = M["Numbers"], M["Hostile"]
for x in NU.DRILLS:
    v = NU.table(x)
    n_years = len(x["periods"])
    assert all(len(col) == n_years for col in v.values()), x["id"]
    assert [v["pbt"][i] - v["tax"][i] for i in range(n_years)] == v["net"], x["id"]
    assert v["rev"][0] - v["cogs"][0] == v["gp"][0], x["id"]
    fired = sorted(s[0] for s in NU.signals(x))
    assert fired == sorted([x["signal"]] + x["also"]), (x["id"], "the figures show", fired, "the text says", x["signal"], x["also"])
    assert set(x["key"]) <= set(r[0] for r in x["rows"] + x["below"]) and x["study"] in KK.MODULES, x["id"]
    assert not {"worry", "signal", "key", "sums"} & set(NU.sheet(x)), "the answer is in the sheet before the visitor wrote one"
assert sum(1 for x in NU.DRILLS if x["free"]) == 4 and len(NU.DRILLS) == 12
SLOTS = {"who", "when", "cost", "wrong", "reject", "stop", "know", "people", "dissent", "plain"}
for x in HO.DECISIONS:
    assert set(x["replies"]) == SLOTS and x["study"] in KK.MODULES, x["id"]
    for rule in HO.RULES:
        assert HO.answered(rule[0], x["replies"][rule[1]], "zzz")[0], ("the ready reply doesn't answer its own question", x["id"], rule[0])
        assert rule[2] != "missing" or rule[3].search(x["model"]), ("the model leaves out", x["id"], rule[0])
VAGUE = "We will close the plant as soon as possible and the volume will be moved to the other site. Everyone agrees with this plan and nothing will be lost."
q = HO.play([VAGUE])
assert len(q) == 1 and q[0]["phrase"].lower() in VAGUE.lower() and q[0]["phrase"] in q[0]["question"]
q = HO.play([VAGUE, "I am sure the plant people can take care of it."])
assert q[1]["press"] is True and q[0]["held"] is False, "a dodge is asked once more"
q = HO.play([VAGUE, "I am sure the plant people can take care of it.", "Honestly it is a good plan for everybody here.", "Because it is a good plan for all."])
assert len(q) == 3 and q[2]["key"] != q[1]["key"], "never a third time"
as_user(None)
assert [i["locked"] for i in ok(call("hostile_list"))["items"]].count(None) == 1
r = ok(call("hostile_open", "plant"))["state"]
assert "model" not in r and "replies" not in r and not r["turns"]
bad(call("hostile_say", "plant", "too short", 0)), bad(call("hostile_say", "price", VAGUE, 0)), bad(call("hostile_say", "plant", VAGUE, "x")), bad(call("hostile_say", ["plant"], VAGUE, 0))
r = ok(call("hostile_say", "plant", VAGUE, 0, []))
assert r["texts"] == [VAGUE] and r["state"]["question"]["n"] == 1 and "held" not in r["state"]
r = ok(call("hostile_say", "plant", "The plant manager does it by 12 March and reports to me.", 1, r["texts"]))
guest = r["texts"]
assert len(guest) == 2 and r["state"]["question"]["n"] == 2 and "held" not in r["state"]["turns"][0], "no verdict before the end"
as_user(ana)
assert ok(call("hostile_keep", "plant", guest))["saved"] is True and ok(call("hostile_keep", "plant", guest))["saved"] is False
assert ok(call("hostile_open", "plant"))["state"]["question"]["n"] == 2
r = ok(call("hostile_say", "plant", LONG, 0))
assert r["behind"] is True and r["state"]["first"] == VAGUE, "a second window never overwrites what was sent"
ok(call("hostile_say", "plant", "It costs 12 million once and saves 4 million a year.", 2))
r = ok(call("hostile_say", "plant", "Our sales director is against it and says one customer will leave.", 3))["state"]
assert r["done"] and r["model"] and all(t["model"] and t["why"] for t in r["turns"]) and 0 <= r["held"] <= 3
ok(call("hostile_again", "plant"))
as_user(bob)
assert ok(call("hostile_open", "plant"))["state"]["first"] == "", "nobody sees somebody else's defence"
r = ok(call("numbers_open", "growth"))
bad(call("numbers_check", "growth", "short", [])), bad(call("numbers_check", {"a": 1}, LONG, [])), bad(call("numbers_open", "nope"))
r = ok(call("numbers_check", "growth", "Customers owe far more than before and the cash is gone.", ["rec", "ocf", "rev", "net", "zzz", 7]))
assert r["answer"]["hit"] and r["run"]
ok(call("numbers_rate", r["run"], "saw")), bad(call("numbers_rate", r["run"], "great")), bad(call("numbers_rate", 10 ** 9, "saw"))
as_user(ana)
bad(call("numbers_rate", r["run"], "saw"))
LT.unlocked = lambda user, was_free=False: False
try:
    for args in (("hostile_open", "breach"), ("hostile_say", "breach", LONG, 0), ("hostile_again", "breach"), ("numbers_open", "cover"), ("numbers_check", "cover", LONG, [])):
        r = call(*args)
        assert r["ok"] is False and r["locked"] == "lifetime", (args, r)
    ok(call("hostile_open", "price")), ok(call("numbers_open", "calm"))
finally:
    LT.unlocked = real

# ---------------------------------------------------------------------------------- round 2: masking, own cases
sys.path.insert(0, str(PROJECT / "client_code"))
MK = importlib.import_module("masking")
RAW = ("Our customer Brightwater Foods Ltd wants a discount. Anna Berg, who runs sales at Brightwater, told me on Tuesday. Berg met Dr. Kowalski in Toronto. Peter agrees. "
       "Zoë said no, and Zoë's team is tired. Call +1 514 555 0199 or anna.berg@brightwater.com, see www.brightwater.com/deal. We grew in 2023 2024 2025 to 12 000 000 units.")
hidden = MK.replace(RAW, MK.suggest(MK.find([RAW])))
for word in ("Brightwater", "brightwater", "Anna", "Berg", "Kowalski", "Toronto", "Peter", "Zoë", "555", "@", "www"):
    assert word not in hidden, (word, hidden)
assert "Tuesday" in hidden and "2023 2024 2025" in hidden and "12 000 000" in hidden and "Person A" in hidden and "Company A" in hidden, hidden
OC = M["OwnCases"]
assert all(m in KK.MODULES for k in OC.KINDS.values() for m in k["study"]) and all(len(k["ask"]) == 3 for k in OC.KINDS.values())
cara, dan = person("cara@example.com", "Cara Lind"), person("dan@example.com", "Dan")
as_user(cara)
BODY = {"situation": "Company A wants a lower price and Person A says they will leave.\n\nWe have two weeks.", "decision": "Do we lower the price?", "zzz": "x"}
bad(call("own_save", None, "Price", "customer", BODY, 0, False), "the tick is needed")
bad(call("own_save", None, "Price", "customer", {"situation": "short"}, 0, True))
bad(call("own_save", None, "Price", "customer", dict(BODY, people="ask anna@corp.com"), 0, True), "contact details are refused")
bad(call("own_save", None, "Price", "customer", dict(BODY, people="call +1 514 555 0199"), 0, True))
own = ok(call("own_save", None, "Price", "customer", BODY, 0, True))["case"]
assert own["rev"] == 1 and "zzz" not in own and own["study"] and len(own["ask"]) == 3
ok(call("own_save", own["id"], "Price 2", "nonsense", BODY, 1, True))
r = ok(call("own_save", own["id"], "Price 3", "money", dict(BODY, answer="From an old window"), 1, True))
assert r["copied"] is True and r["case"]["id"] != own["id"] and ok(call("own_get", own["id"]))["case"]["title"] == "Price 2", "both windows are kept"
assert ok(call("own_mark", own["id"], 1, True))["marks"] == [False, True, False]
bad(call("own_mark", own["id"], 3, True))
st = ok(call("hostile_say", "own:" + own["id"], "We keep the price as it is and offer a longer contract instead. " * 2, 0))["state"]
assert st["own"] and st["question"]
as_user(dan)
bad(call("own_get", own["id"])), bad(call("own_delete", own["id"])), bad(call("own_mark", own["id"], 0, True)), bad(call("hostile_open", "own:" + own["id"]))
assert not ok(call("own_list"))["items"]

# ---------------------------------------------------------------------------------- round 2: memo
as_user(cara)
MEMO = {"to": "The board", "sender": "Cara", "day": "2026-12-27", "decision": "Close the shop in Lakeside by 30 June.", "why": "It lost 200,000 dollars in each of the last two years.",
        "options": [{"name": "Close it", "good": "Stops the loss", "bad": "Eleven people lose their job"}, {"name": "Keep it", "good": "No upheaval", "bad": "Another 200,000 dollars"}, {"x": 1}, "junk"],
        "risk": "Two of our best people may leave early.", "stop": "We stop if a buyer signs before 1 May.", "ask": "Approve this at the meeting on 14 January."}
good = ok(call("memo_check", MEMO))["checks"]
assert all(x["ok"] for x in good), [x for x in good if not x["ok"]]
r = {x["key"]: x["ok"] for x in ok(call("memo_check", dict(MEMO, decision="We should leverage synergies soon.", options=[{"name": "One"}], stop="If it goes wrong", ask="Please agree", why="a " * 450)))["checks"]}
assert not any(r[k] for k in ("decision", "options", "against", "number", "stop", "ask", "length", "fuzzy")), r
bad(call("memo_save", None, "", {}, 0))
mm = ok(call("memo_save", None, "Lakeside", MEMO, 0))["memo"]
assert mm["day"] == "2026-12-27" and len(mm["options"]) == 2
ok(call("memo_save", mm["id"], "Lakeside 2", MEMO, 1))
r = ok(call("memo_save", mm["id"], "Lakeside 3", MEMO, 1))
assert r["copied"] and len(ok(call("memo_list"))["items"]) == 2
import io, zipfile  # noqa: E402,E401
f = anvil.server.call("memo_file", mm["id"], "docx")["file"]
z = zipfile.ZipFile(io.BytesIO(f.get_bytes()))
assert b"Lakeside" in z.read("word/document.xml") and f.name.endswith(".docx")
import xml.dom.minidom  # noqa: E402
[xml.dom.minidom.parseString(z.read(n)) for n in z.namelist()]
assert "WHAT" not in anvil.server.call("memo_file", mm["id"], "txt")["file"].get_bytes().decode("utf-8")
as_user(dan)
bad(call("memo_get", mm["id"])), bad(call("memo_delete", mm["id"])), bad(call("memo_file", mm["id"], "txt"))

# ---------------------------------------------------------------------------------- round 2: coach and client
CO = M["Coach"]
eve = person("eve@example.com", "Eve")
as_user(dan)
assert ok(call("coach_home"))["started"] is False
bad(call("coach_invite", "C.L.")), ok(call("coach_start", "Dan Coach", "Quiet Rooms")), bad(call("coach_invite", "x"))
inv = ok(call("coach_invite", "C.L."))["client"]
LT.unlocked = lambda user, was_free=False: False
r = call("coach_invite", "Second")
assert r["ok"] is False and r["locked"] == "lifetime", "one client is free"
r = call("coach_assign", inv["id"], "hostile", "breach")
assert r["ok"] is False
LT.unlocked = real
bad(call("coaching_join", inv["token"]), "not your own invitation")
as_user(None)
r = ok(call("coaching_invite", inv["token"]))
assert r["coach"] == {"name": "Dan Coach", "practice": "Quiet Rooms"} and "email" not in json.dumps(r) and not ok(call("coaching_invite", "x" * 20))["found"]
as_user(cara)
link = ok(call("coaching_join", inv["token"]))["id"]
as_user(eve)
bad(call("coaching_join", inv["token"]), "one invitation, one client")
assert not ok(call("coaching_invite", inv["token"]))["found"]
for args in (("coach_client", link), ("coach_notes", link, "x", 0), ("coach_assign", link, "own", None, "A title", "A question that is long enough", None), ("coach_end", link), ("coaching_leave", link), ("coaching_file", link)):
    bad(call(*args), args)
as_user(dan)
bad(call("coach_assign", link, "challenge", "ch-core-NOPE")), bad(call("coach_assign", link, "own", None, "Hi", "short")), bad(call("coach_assign", link, "zzz"))
own_task = ok(call("coach_assign", link, "own", None, "Your week", "What did you put off this week, and why?", (now + dt.timedelta(days=5)).date().isoformat()))["task"]
ch_task = ok(call("coach_assign", link, "challenge", "ch-core-board"))["task"]
bad(call("coach_reply", own_task["id"], "Nice"), "nothing is released yet")
as_user(cara)
bad(call("coaching_release", own_task["id"], True), "nothing written yet")
ok(call("coaching_draft", own_task["id"], "I put off the talk with Person A because I like them."))
bad(call("coaching_draft", ch_task["id"], "x"))
as_user(dan)
t = next(x for x in ok(call("coach_client", link))["tasks"] if x["id"] == own_task["id"])
assert t["answer"] is None and "draft" not in t and "put off the talk" not in json.dumps(ok(call("coach_client", link))), "the coach sees nothing before the release"
assert cara["email"] not in json.dumps([call("coach_client", link), call("coach_home")])
as_user(cara)
ok(call("coaching_release", own_task["id"], True))
ok(call("own_share", own["id"], link)), bad(call("own_share", own["id"], "zzz"))
as_user(dan)
r = ok(call("coach_client", link))
assert "put off the talk" in json.dumps(r) and r["shared"][0]["id"] == own["id"]
ok(call("coach_reply", own_task["id"], "What would the talk cost you?"))
n1 = ok(call("coach_notes", link, "First window", 0))
r = ok(call("coach_notes", link, "Second window", 0))
assert r["merged"] and "First window" in r["notes"] and "Second window" in r["notes"], "no note is lost"
as_user(cara)
everything = json.dumps([call("coaching_home"), call("coaching_task", own_task["id"]), call("coaching_invite", inv["token"])])
assert "First window" not in everything and "C.L." not in everything, "a client never reads the coach's notes or label"
ok(call("coaching_release", own_task["id"], False))
as_user(dan)
assert "put off the talk" not in json.dumps(ok(call("coach_client", link))), "taken back"
as_user(cara)
ok(call("coaching_release", own_task["id"], True))
LT.unlocked = lambda user, was_free=False: user == dan
ok(call("get_challenge", "ch-core-board"), "a case from a coach with lifetime access opens")
LT.unlocked = lambda user, was_free=False: False
if KK.call_for(now.date()) != "ch-core-board":
    bad(call("get_challenge", "ch-core-board"))
LT.unlocked = real
ok(call("coaching_leave", link))
assert "put off the talk" in json.dumps(ok(call("coaching_home"))) and b"put off the talk" in anvil.server.call("coaching_file", link)["file"].get_bytes(), "the client keeps the answers"
as_user(dan)
r = ok(call("coach_client", link))
assert "put off the talk" not in json.dumps(r) and not r["shared"] and r["notes"], "gone for the coach, who keeps only their own notes"
bad(call("coach_assign", link, "challenge", "ch-core-board")), bad(call("coach_reply", own_task["id"], "x"))
# invoices: whole cents
assert [CO.scaled(x, 2, 10 ** 8) for x in ("1,234.50", "12,5", "0.005", "", "-1", "1e9", "9" * 40, "NaN", None, "1000000.01")] == [123450, 1250, 1, None, None, None, None, None, None, None]
p, l, t, sub, total = CO.add_up([{"text": "Session", "qty": "1.5", "price": "199.99"}, {"text": "Prep", "qty": "", "price": "80"}, {}], [{"name": "GST", "rate": "5"}, {"name": "QST", "rate": "9.975 %"}])
assert p is None and [x["cents"] for x in l] == [29999, 8000] and [x["cents"] for x in t] == [1900, 3790] and (sub, total) == (37999, 43689), (p, l, t, sub, total)
assert CO.add_up([{"text": "a", "price": "1000000.01"}], [])[0] and CO.add_up([{"text": "a", "qty": "999.01", "price": "1"}], [])[0] and CO.add_up([{"text": "a", "price": "1"}], [{"name": "T", "rate": "50.001"}])[0] and CO.add_up("junk", None)[0]
today_s = now.date().isoformat()
bad(call("coach_invoice_new", link, "Cara", [{"text": "Session", "price": "100"}], [], "CAD", today_s), "own details first")
ok(call("coach_details", {"business": "Quiet Rooms", "prefix": "QR-", "tax_ids": "GST 123"}, 7)), ok(call("coach_details", {"business": "Quiet Rooms", "prefix": "QR-"}, 3))
i1 = ok(call("coach_invoice_new", link, "Cara Lind\n1 Main Street", [{"text": "Session", "price": "100"}], [], "cad", today_s))["invoice"]
i2 = ok(call("coach_invoice_new", None, "Somebody", [{"text": "Session", "price": "100"}], [], "CAD", today_s))["invoice"]
assert (i1["number"], i2["number"], i1["total"]) == ("QR-0007", "QR-0008", "100.00"), (i1, i2)
bad(call("coach_invoice_new", link, "Cara", [{"text": "Session", "price": "100"}], [], "CAD", "9999-12-31")), bad(call("coach_invoice_new", link, "Cara", [], [], "C$", today_s))
assert ok(call("coach_invoice_void", i1["id"]))["invoice"]["void"] is True
as_user(eve)
bad(call("coach_invoice", i1["id"])), bad(call("coach_invoice_void", i2["id"])), bad(call("coach_invoices"))

# ---------------------------------------------------------------------------------- round 2: Monday decision
MO = M["Monday"]
assert set(MO.CHOICES) == set(KK.CALL_ROTATION) and all(len(v) == 3 and all(5 < len(x) < 110 for x in v) for v in MO.CHOICES.values()), set(MO.CHOICES) ^ set(KK.CALL_ROTATION)
cid = KK.call_for(now.date())
crowd = [person("m%d@example.com" % i, "M%d" % i) for i in range(10)]
as_user(crowd[0])
assert ok(call("monday_choice", cid))["options"] is None
bad(call("monday_choose", cid, 0), "an answer comes first")
for i, u in enumerate(crowd):
    as_user(u)
    ok(call("submit_challenge", cid, LONG, [True]))
    bad(call("monday_choose", cid, 3)), bad(call("monday_choose", cid, None))
    r = ok(call("monday_choose", cid, i % 2))
    ok(call("monday_choose", cid, i % 2))
    assert (r["tally"]["counts"] is None) == (i < 9) and r["tally"]["n"] == i + 1, r
assert r["tally"]["counts"] == [5, 5, 0]
crowd[0]["is_demo"] = True
assert MO.tally(cid)["n"] == 9, "sample accounts never count"
assert ok(call("monday_optin", True))["optin"] is True and ok(call("monday_preview"))["letter"]["subject"]
f = anvil.server.call("monday_calendar")["file"].get_bytes().decode()
assert "RRULE:FREQ=WEEKLY" in f and all(len(x.encode()) <= 75 for x in f.split("\r\n"))
assert denied("admin_monday")
as_user(admin)
assert ok(call("admin_monday"))["optin"] == 1

# ---------------------------------------------------------------------------------- round 2: peer groups
CI = M["Circles"]
as_user(cara)
bad(call("circle_create", "Peers", "Cara", "Nowhere", "", True)), bad(call("circle_create", "Peers", "Cara", "Education", "", False)), bad(call("circle_create", "Peers", "c@x.com", "Education", "", True))
g = ok(call("circle_create", "Peers", "Cara", "Education", "I run a school.", True))["id"]
gt = ok(call("circle_get", g))["token"]
as_user(None)
r = ok(call("circle_invite", gt))
assert r["taken"] == ["Education"] and r["left"] == 4 and "Cara" not in json.dumps(r)
as_user(dan)
bad(call("circle_get", g)), bad(call("circle_say", g, "take", LONG)), bad(call("circle_join", gt, "Dan", "Education", "", True), "one of each industry")
ok(call("circle_join", gt, "Dan", "Consulting and law", "", True))
bad(call("circle_say", g, "comment", "Hello all"), "your own take first"), bad(call("circle_put_out", g, "x")), bad(call("circle_new_link", g))
as_user(cara)
ok(call("circle_say", g, "take", LONG)), bad(call("circle_say", g, "take", LONG)), ok(call("circle_say", g, "comment", "What do you think?"))
as_user(dan)
r = ok(call("circle_get", g))
assert not r["takes"] and not r["comments"] and r["waiting"] == 1 and LONG not in json.dumps(r), "nothing before your own take"
ok(call("circle_say", g, "take", "I would ask the customers first. " * 4))
r = ok(call("circle_get", g))
assert len(r["takes"]) == 1 and "cara@" not in json.dumps(r)
post = r["takes"][0]["id"]
bad(call("circle_unsay", post)), bad(call("circle_report", post, "because")), ok(call("circle_report", post, "Unkind or insulting")), ok(call("circle_report", post, "Unkind or insulting"))
assert denied("admin_circles") and denied("admin_circle_report", "x", "hide")
as_user(eve)
bad(call("circle_report", post, "Unkind or insulting"), "strangers can't report into a group")
as_user(admin)
rep = ok(call("admin_circles"))["items"]
assert len(rep) == 1 and rep[0]["status"] == "open" and call("admin_overview")["reports_open"] == 1
bad(call("admin_circle_report", rep[0]["id"], "zzz")), ok(call("admin_circle_report", rep[0]["id"], "hide"))
as_user(dan)
assert ok(call("circle_get", g))["takes"][0]["hidden"] and LONG not in json.dumps(ok(call("circle_get", g)))
as_user(cara)
ok(call("circle_leave", g)), bad(call("circle_get", g))
as_user(dan)
r = ok(call("circle_get", g))
assert not r["takes"] and not r["comments"] and r["owner"] is True and len(r["members"]) == 1, "leaving takes everything along"
as_user(admin)
assert ok(call("admin_circles"))["items"][0]["text"] == LONG, "a report keeps its copy"
for i, u in enumerate(crowd[:5]):
    as_user(u)
    if not i:
        bad(call("circle_wish", "M0", "Education", "", True, False), "read what is shown first")
    r = ok(call("circle_wish", "M%d" % i, CI.INDUSTRIES[1 if i == 4 else i], "", True, True))
    assert r["matched"] is False
as_user(crowd[5])
assert ok(call("circle_wish", "M5", CI.INDUSTRIES[9], "", True, True))["matched"] is True
r = ok(call("circle_get", ok(call("circle_home"))["items"][0]["id"]))
assert len(r["members"]) == 5 and len(set(m["industry"] for m in r["members"])) == 5 and r["token"] is None and not r["owner"]
as_user(crowd[4])
assert ok(call("circle_home"))["wish"] and not ok(call("circle_home"))["items"]

# ---------------------------------------------------------------------------------- round 2: skill record, reviewer, 90 days
as_user(cara)
ok(call("submit_challenge", "ch-core-decide", LONG, [True, True]))
att = ok(call("get_challenge", "ch-core-decide"))["attempts"][0]["id"]
lk1, lk2 = ok(call("create_review_link", att))["token"], ok(call("create_review_link", att))["token"]
as_user(None)
ok(call("submit_review", lk1, "Quiet Quentin", [True], "Not for others")), ok(call("submit_review", lk2, "Open Olga", [True], "Good and short", True))
as_user(cara)
r = ok(call("my_record"))
assert r["open"] is False and r["token"] is None and r["record"]["others"] == 1 and [n["by"] for n in r["record"]["notes"]] == ["Open Olga"]
tok = ok(call("record_set", True))["token"]
as_user(None)
r = ok(call("get_record", tok))
assert r["found"] and "Quentin" not in json.dumps(r) and "Not for others" not in json.dumps(r) and LONG not in json.dumps(r) and "@" not in json.dumps(r)
as_user(cara)
ok(call("record_set", None, {"notes": False}))
as_user(None)
assert not ok(call("get_record", tok))["record"]["notes"]
as_user(cara)
tok2 = ok(call("record_set", None, None, True))["token"]
as_user(None)
assert ok(call("get_record", tok))["found"] is False and ok(call("get_record", tok2))["found"] is True
as_user(cara)
ok(call("record_set", False))
as_user(None)
assert ok(call("get_record", tok2)) == {"ok": True, "found": False}
as_user(person("noname@example.com"))
bad(call("record_set", True), "a name comes first")

assert denied("admin_experts") and denied("admin_brief") and denied("admin_expert_save", None, "Real Person", "CEO", "https://x.org", True, today_s, True)
as_user(admin)
assert not ok(call("admin_experts"))["items"], "no invented reviewer, ever"
case_id = KK.CASES[0]["id"]
bad(call("admin_expert_save", None, "Test Person", "CEO", "http://x.org", True, today_s, True)), bad(call("admin_expert_save", None, "Test Person", "CEO", "https://x.org", True, "", True))
bad(call("admin_expert_save", None, "Test Person", "CEO", "https://x.org", False, today_s, True), "never shown before they agreed")
x = ok(call("admin_expert_save", None, "Test Person", "CEO", "https://x.org", False, "", False))["item"]
ok(call("admin_expert_comment", x["id"], None, "case:" + case_id, "This is what I would have done differently.", today_s, True))
ok(call("admin_expert_comment", x["id"], None, "challenge:ch-core-decide", "This is what I would have done differently.", today_s, True)), bad(call("admin_expert_comment", x["id"], None, "case:zzz", LONG, today_s, True))
as_user(None)
assert ok(call("get_case", case_id))["experts"] == [] and ok(call("reveal_challenge", "ch-core-decide"))["experts"] == []
as_user(admin)
ok(call("admin_expert_save", x["id"], "Test Person", "CEO", "https://x.org", True, today_s, True))
as_user(None)
assert ok(call("get_case", case_id))["experts"][0]["name"] == "Test Person" and len(ok(call("reveal_challenge", "ch-core-decide"))["experts"]) == 1
assert "Test Person" not in json.dumps(ok(call("get_challenge_preview", "ch-core-decide"))), "a comment never comes before the answer"
as_user(admin)
ok(call("admin_expert_delete", x["id"]))
assert not ok(call("get_case", case_id))["experts"] and not list(T.expert_comments.search())
assert anvil.server.call("admin_brief", True)["file"].name.endswith(".docx") and ok(call("admin_brief"))["brief"]["asks"]

TR, N9 = M["Transition"], M["content_ninety"]
assert set(N9.ROLES) == set(TR.ROLE_KEYS)
for role in N9.ROLES:
    ids = [i[0] for part in N9.lists_for(role).values() for i in part]
    assert len(ids) == len(set(ids)) and all(1 <= i[1] <= 13 for part in N9.lists_for(role).values() for i in part), role
as_user(cara)
bad(call("transition_item", "m-boss", True))
ok(call("start_transition", "cfo", TR.SITUATION_KEYS[0], TR.ORIGIN_KEYS[0], today_s))
ok(call("transition_item", "n-cfo-weeks", None, "4.2 months")), ok(call("transition_item", "n-cfo-weeks", True)), bad(call("transition_item", "n-ceo-cash", True))
r = ok(call("get_transition_plan", "cfo", TR.SITUATION_KEYS[0], TR.ORIGIN_KEYS[0]))
item = next(i for part in r["lists"] for i in part["items"] if i["id"] == "n-cfo-weeks")
assert item["done"] is True and item["note"] == "4.2 months"
assert "4.2 months" not in json.dumps(ok(call("get_transition_plan", "ceo", TR.SITUATION_KEYS[0], TR.ORIGIN_KEYS[0])))
assert b"BEGIN:VEVENT" in anvil.server.call("transition_calendar")["file"].get_bytes()
as_user(None)
assert "4.2 months" not in json.dumps(ok(call("get_transition_plan", "cfo", TR.SITUATION_KEYS[0], TR.ORIGIN_KEYS[0])))
as_user(cara)
ok(call("own_delete", own["id"]))
assert not list(T.hostile_runs.search(user=cara, decision="own:" + own["id"])), "deleted means gone"
as_user(None)
for name in ("own_list", "memo_list", "coach_home", "coaching_home", "circle_home", "my_record", "monday_choice", "transition_item"):
    assert denied(name, "x") if name in ("monday_choice", "transition_item") else denied(name), name

# ---------------------------------------------------------------------------------- every callable is covered by a permission check
# A callable that changes data without require_user / a C.require_* check is a security hole. List the public ones here.
PUBLIC = {"log_client_error", "session_ping", "get_me", "submit_feedback", "legal_state", "legal_accept", "get_catalog", "get_track", "get_module", "get_cases",
          "get_case", "get_honour_roll", "get_credential", "get_invite", "get_boardroom_call", "get_challenge_preview",
          "reveal_challenge", "get_review", "submit_review", "get_transition_options", "get_transition_plan", "lifetime_status", "lifetime_confirm",
          "boardroom_list", "boardroom_example", "boardroom_open", "boardroom_write", "boardroom_rate",
          "hostile_list", "hostile_open", "hostile_say", "numbers_list", "numbers_open", "numbers_check",
          "coaching_invite", "circle_invite", "get_record", "recordings_page", "recordings_all", "recording_link", "principle_for", "principles_all",}
for name, (f, need) in sorted(anvil.server.CALLABLES.items()):
    if name in PUBLIC:
        continue
    assert need, "%s is callable by anyone: add require_user=True (or list it in PUBLIC in test_server.py)" % name

print("ALL OK (%d server functions)" % len(anvil.server.CALLABLES))
