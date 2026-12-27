"""The hostile board member (2026-12-27): defend one decision in writing against three follow-up questions, then read a model reply.

There is no AI in it and the page says so. The questions come from RULES, a fixed list that reads what was written: each rule
looks for a phrase ("as soon as possible") or for something that is missing (no date anywhere), and its question always
quotes the words it picked on. If a reply doesn't answer the question, the same rule asks once more. At the end every
question shows its rule, whether the reply answered it and the words that did, next to a ready reply (content_hostile.py).

Everything is worked out again from the saved texts (play), so the browser never sends a verdict. A text can't be changed once
it is sent. texts = [the decision, reply 1, reply 2, reply 3].
Members: table hostile_runs (user, decision, own_case, texts, held, started, updated, finished). Visitors: the first decision,
with their texts kept in their own browser (hostile_keep saves them after signing up).
A member's own case (OwnCases.py) can be defended too: decision "own:<case id>", without a ready reply.
"""
import re

import anvil.server
from anvil.tables import app_tables
import anvil.tables as tables

from . import common as C
from . import Curriculum as K
from . import Lifetime
from .content_hostile import DECISIONS

BY_ID = {d["id"]: d for d in DECISIONS}
QUESTIONS = 3
FIRST_MIN, REPLY_MIN, TEXT_MAX = 80, 30, 2500
GUEST = DECISIONS[0]["id"]     # the one a visitor may play without an account
OWN_DIRECTOR = {"name": "The director opposite you", "title": "Read your paper last night", "line": "Knows nothing about your company except what you write here."}

I = re.IGNORECASE
MONTH = r"(january|february|march|april|may|june|july|august|september|october|november|december)"
DATE = re.compile(r"\b(\d{1,2}(st|nd|rd|th)?\s+(of\s+)?%s|%s\s+\d{1,4}|(mon|tues|wednes|thurs|fri|satur|sun)day|today|tonight|tomorrow|this (morning|afternoon|evening|week|month)|"
                  r"next (week|month|quarter)|(within|in|after|over) (the next )?(\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve|a|an) (hour|day|week|month|quarter|year)s?|"
                  r"(by|before|until|from|in|since) (the )?((end|start|middle) of )?(the )?(%s|noon|midnight|year|month|quarter|q[1-4]|20\d\d)|week \d+|q[1-4]|\d{1,2}([:.]\d\d)? ?(am|pm|o'clock))\b" % (MONTH, MONTH, MONTH), I)
MONEY = re.compile(r"([$€£]\s?\d[\d,.]*\s?(k|m|bn|million|billion|thousand)?|\b\d[\d,.]*\s?(dollars|euros|pounds|million|billion|thousand|percent|per cent|%)|\b\d[\d,.]*%)", I)
NUMBER = re.compile(r"(\d|\b(two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|thirty|hundred|thousand|million|billion|half|third|quarter|double)\b)", I)
OWNER = re.compile(r"\b(I will|I'll|I(?: am|'m) (the|responsible|in charge|leading|running|signing|accountable)|I own|I decide|I sign|I take|I lead|I run|my (job|decision|name)|(the |our )?(chief \w+( officer)?|ceo|cfo|coo|cto|cio|ciso|chro|cmo|(finance|sales|hr|operations|plant|service|project|legal|marketing|product|people|safety|country|regional|quality|it) (director|manager|head|lead|chief)|head of \w+|"
                   r"director of \w+|general counsel|chair(man|woman|person)?|controller|treasurer|chief))\b", I)
STOP = re.compile(r"\b(if|unless|until|stop|reverse|pull out|walk away|threshold|trigger|go back|undo|below|above|more than|fewer than|less than|at least|off track|changes? (the|my|our) (plan|answer|mind)|(under|over) [\d$€£]\S*)", I)
OTHER = re.compile(r"\b(instead of|rather than|reject(ed)?|ruled out|alternativ\w*|options?|considered|looked at|compared|the other (way|choice|plan|path)|could have|decided against|said no to)\b", I)
AGAINST = re.compile(r"\b(disagree\w*|against|doubts?|doubtful|object\w*|oppos\w+|worr(y|ies|ied)|unhappy|sceptical|skeptical|pushed back|would (rather|prefer|wait|have|pick|choose)|not convinced|argued|nobody (else )?(was|has been) asked)\b", I)
FIRST = re.compile(r"\b(first|before|face to face|in person|myself|call(s|ed)?|meet(s|ing)?|tell(s)?|told|hear(s)?|learns?|write|letter|speak|talk)\b", I)
EVIDENCE = re.compile(r"\b(know|knew|measured|tested|asked|counted|data|audited|evidence|because|guess(ing)?|checked|seen|saw|shows?|showed|found)\b", I)
LIMIT = re.compile(r"\b(unless|except|if|but|could|might|risk|wrong|not every|most|some|about|guess|exception)\b", I)

HEDGE = re.compile(r"\b(hopefully|I (would )?hope( to| that)?|we hope( to| that)?|I think|I guess|I feel|probably|perhaps|maybe|ideally|we (will|would) try( to)?|I (will|would) try( to)?|try to|aim to|should be able to|"
                   r"more or less|as far as possible|as much as possible|where possible|if possible)\b", I)
VAGUE = re.compile(r"\b(as soon as (possible|we can|practical)|asap|soon|shortly|in due course|quickly|in the (coming|next few) (days|weeks|months)|in the near future|over time|eventually|later on|at some point|"
                   r"when the time is right|in good time|promptly|going forward)\b", I)
NOBODY = re.compile(r"\b((will|would|should|must|can|needs? to|has to|have to) (then )?be (\w+ly )?(done|handled|reviewed|looked at|addressed|managed|dealt with|communicated|informed|told|monitored|checked|implemented|"
                    r"decided|assessed|contacted|offered|arranged|sorted|fixed|moved|closed|cut)|someone (will|should|must)|somebody (will|should|must)|the team (will|should|must)|people (will|should) take care)\b", I)
ABSOLUTE = re.compile(r"\b(no risks?|zero risk|risk[- ]free|guaranteed?|certainly|definitely|without (any )?doubt|always|never fails?|nobody will|no one will|everyone will|everybody will|100 ?%|impossible|completely safe|"
                      r"cannot fail|can't fail|will not fail|won't fail|obviously|clearly)\b", I)
JARGON = re.compile(r"\b(synerg\w+|leverag\w+|holistic\w*|robust|align(ed|ment|ing)?|strategic(ally)?|stakeholders?|transformati\w+|optimi[sz]\w+|streamlin\w+|best[- ]in[- ]class|world[- ]class|"
                    r"right[- ]?siz\w+|low[- ]hanging fruit|value[- ]add\w*|win[- ]win|empower\w*|paradigm|ecosystems?|seamless\w*|proactive\w*|roadmap)\b", I)
CROWD = re.compile(r"\b(everyone (agrees|supports|is on board|is behind)|everybody (agrees|supports)|we all agree|all (agree|support)|the (whole |entire )?(management |leadership |executive )?team (agrees|supports|is aligned|is behind|fully supports|backs)|"
                   r"(there is|with) (broad|full|general) (agreement|support)|consensus|unanimous\w*)\b", I)
STUDY = re.compile(r"\b(task ?force|working group|steering (group|committee)|consultants?|further (study|analysis|review)|more (analysis|research|data)|(commission|carry out|do|launch|start) a (full |detailed )?(study|review|analysis)|"
                   r"(study|analy[sz]e|look into|explore|evaluate) (it|this|the|all)( \w+){0,2})\b", I)
WAIT = re.compile(r"\b(wait (for|until|and see|a|to)|hold off|postpone|delay|monitor( the)?( situation)?|keep an eye|for now|put (it|this) on hold|pause)\b", I)
PEOPLE = re.compile(r"\b(lay[- ]?offs?|redundan\w+|let (\w+ )?(people|staff|them|him|her) go|job (cuts|losses)|cut (\d+ |the )?(jobs|staff|people)|headcount|dismiss\w*|restructur\w+|clos(e|ing|ure)\b[^.!?]{0,24}\b(plants?|factor(y|ies)|offices?|sites?|shops?|branch(es)?|stores?|depots?)|fire (him|her|them|the|\d+)|replace (him|her|them))\b", I)
COMMIT = re.compile(r"\b(I|we)( |')(would|will|'?ll|recommend|propose|decide|suggest|want|choose|appoint|close|raise|cut|stop|keep|tell|start|leave|pay)\b", I)

# key, slot, kind ("said" = a phrase in the last text, "missing" = nothing like it in any text), what to look for,
# the question (%s = the words it picks on), what the rule is, the test a reply must pass, the second question
RULES: list = [
    ("nobody", "who", "said", NOBODY, "You wrote “%s”. By whom? Give me one person, not a department.",
     "Work that “will be done” has no owner.", OWNER, "I asked who. You wrote “%s”. I still don't know whose name goes next to this."),
    ("vague", "when", "said", VAGUE, "“%s”. I have a diary in front of me. Which day?",
     "Words like “soon” let everybody hear the date they like.", DATE, "I asked for a day. You wrote “%s”. That is not a day."),
    ("absolute", "wrong", "said", ABSOLUTE, "You wrote “%s”. I have never seen that in thirty years. What would make it untrue?",
     "A certain claim invites one counterexample, and then nobody believes the rest.", LIMIT, "You wrote “%s”. That sounds just as certain as before. Name one thing that could go wrong."),
    ("crowd", "dissent", "said", CROWD, "“%s”. Then nobody has thought about it. Who was against it, and what did they say?",
     "A board trusts a proposal more when it hears the best objection from you.", AGAINST, "I asked who objected. You wrote “%s”. Has nobody told you, or did you not ask?"),
    ("hedge", "know", "said", HEDGE, "You wrote “%s”. Which part do you know, and which part are you guessing?",
     "Hedging hides where the uncertainty really is. Say what is known and what is not.", EVIDENCE, "You wrote “%s”. I still can't tell what you know from what you wish."),
    ("study", "stop", "said", STUDY, "“%s”. What could it tell you that would change your answer?",
     "Another review is only worth it when some result would change the decision.", STOP, "You wrote “%s”. If no result would change your mind, why are we paying for it?"),
    ("wait", "cost", "said", WAIT, "You wrote “%s”. What does each week of that cost us?",
     "Waiting is a decision too, and it has a price.", NUMBER, "You wrote “%s”. I asked for a number."),
    ("people", "people", "said", PEOPLE, "“%s”. Real people are going to hear that. Who hears it first, and from whom?",
     "In every decision about people, the order in which they hear it is part of the decision.", FIRST, "You wrote “%s”. I asked who hears it first, and from whom."),
    ("jargon", "plain", "said", JARGON, "“%s”. Say that again as you would say it to your neighbour.",
     "A word that fits every company says nothing about yours.", None, "You wrote “%s”. Try once more, without that word."),
    ("nodate", "when", "missing", DATE, "You wrote “%s”. There is no date in anything you have told me. When does it start, and when will we know?",
     "There was no date anywhere in what you wrote.", DATE, "I asked for a date. You wrote “%s”. I can't find one in there."),
    ("nocost", "cost", "missing", MONEY, "You wrote “%s”. I see no price. What does it cost, and what does it bring?",
     "There was no amount of money and no percentage anywhere in what you wrote.", MONEY, "I asked for a figure. You wrote “%s”. A rough one will do."),
    ("noother", "reject", "missing", OTHER, "You wrote “%s”. As opposed to what? Tell me what you turned down, and why.",
     "You named no other option. A board that sees one road wonders what you didn't show it.", OTHER, "You wrote “%s”. What was the second-best idea?"),
    ("nostop", "stop", "missing", STOP, "You wrote “%s”. Suppose it goes badly. What would make you stop?",
     "Nothing you wrote says when you would turn back.", STOP, "You wrote “%s”. I asked at what point you would stop."),
    ("noowner", "who", "missing", OWNER, "You wrote “%s”. If it fails, who stands in this room and explains it?",
     "Nobody was named as the one who answers for it.", OWNER, "I asked for a name or a job title. You wrote “%s”."),
    ("figure", "wrong", "said", MONEY, "You wrote “%s”. Say that figure is a third too kind. Do you still want to do it?",
     "One figure without a range asks the board to believe in luck.", LIMIT, "You wrote “%s”. And if it is a third worse? Yes or no, and why?"),
    ("last", "know", "always", None, "You wrote “%s”. What is the one thing about this you hope I won't ask?",
     "None of the other rules found an opening. This question is the hardest one to answer, and it is always open.", EVIDENCE, "You wrote “%s”. Then I will ask it: what don't you know?"),
    ("proud", "dissent", "always", None, "You wrote “%s”. Who in your company thinks that is a mistake?",
     "None of the other rules found an opening. Somebody always disagrees, and a board wants to know that you listened.", AGAINST, "You wrote “%s”. Somebody must have said something."),
    ("simple", "plain", "always", None, "You wrote “%s”. Give me the whole decision again in one sentence.",
     "None of the other rules found an opening. If it fits in one sentence, people can carry it out.", None, "You wrote “%s”. One sentence, please."),
]
RULE = {r[0]: r for r in RULES}
SHAPE = {"who": "One name or job title, and how often that person reports.", "when": "A start date, and the date on which everyone will know if it works.",
         "cost": "What it costs once, what it costs or brings every year, and where the money comes from.",
         "wrong": "What happens if your main figure is a third worse, and the point at which you would say no.",
         "reject": "The second-best option, and the one reason it lost.", "stop": "A number or an event that makes you stop, decided before you start.",
         "know": "Two short lists: what you have measured, and what you are guessing.", "people": "Who hears it first, from whom, and who must not read it somewhere else.",
         "dissent": "The person who disagrees, their best argument, and what you changed because of it.", "plain": "One sentence without a word that needs explaining."}


# ------------------------------------------------------------------------------------------- the rules at work
def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def _short(s, words=16):
    w = s.strip().strip("\"“”").split()
    return " ".join(w[:words]) + (" ..." if len(w) > words else "").rstrip() if len(w) > words else " ".join(w).rstrip(".")


def core_sentence(text):
    """The sentence a question about something missing quotes: the first one that commits to something, else the first."""
    s = _sentences(text)
    return next((x for x in s if COMMIT.search(x)), s[0] if s else text)


def answered(key, reply, phrase):
    """(True / False, the words that did it) for a reply to one rule's question."""
    test = RULE[key][6]
    if key == "jargon":
        ok = phrase.lower() not in reply.lower() and not JARGON.search(reply)
        return ok, _short(reply) if ok else ""
    if key == "simple":
        ok = len(_sentences(reply)) == 1 and len(reply.split()) <= 40
        return ok, _short(reply) if ok else ""
    if key == "vague" and not DATE.search(reply):
        return False, ""
    m = test.search(reply)
    return bool(m), m.group(0).strip() if m else ""


def _pick(texts, used):
    """The next (rule, phrase): what the last text says comes first, then what is missing from all of them."""
    last, everything = texts[-1], "\n".join(texts)
    for key, _slot, kind, rx, *_ in RULES:
        if key in used:
            continue
        if kind == "said":
            m = rx.search(last)
            if m:
                return key, m.group(0).strip()
        elif kind == "missing" and not rx.search(everything):
            return key, _short(core_sentence(texts[0]))
        elif kind == "always":
            return key, _short(core_sentence(last))
    return "last", _short(core_sentence(last))


def play(texts):
    """texts -> [{n, key, press, phrase, question, why, reply, held, words}] : the questions asked so far, the last one perhaps open."""
    out: list = []
    used = set()
    if not texts:
        return out
    for n in range(QUESTIONS):
        said = texts[:n + 1]
        prev = out[-1] if out else None
        if prev and not prev["held"] and not prev["press"]:
            key, press, phrase = prev["key"], True, _short(prev["reply"])
        else:
            key, phrase = _pick(said, used)
            press = False
        used.add(key)
        r = RULE[key]
        q = {"n": n + 1, "key": key, "press": press, "phrase": phrase, "question": (r[7] if press else r[4]) % phrase, "why": r[5], "slot": r[1],
             "reply": None, "held": None, "words": ""}
        out.append(q)
        if len(texts) <= n + 1:
            break
        q["reply"] = texts[n + 1]
        q["held"], q["words"] = answered(key, q["reply"], out[-2]["phrase"] if press and key == "jargon" else phrase)
    return out


def clean_texts(texts):
    out = []
    for i, t in enumerate(texts if isinstance(texts, (list, tuple)) else []):
        t = C.text(t, TEXT_MAX, multiline=True)
        if i > QUESTIONS or len(t) < (REPLY_MIN if i else FIRST_MIN):
            break
        out.append(t)
    return out


def brief(d):
    return {"id": d["id"], "title": d["title"], "company": d["company"], "role": d["role"], "minutes": d["minutes"], "free": d["free"], "photo": d["photo"],
            "director": d["director"], "own": False}


def state_of(d, texts):
    qs = play(texts)
    done = len(texts) > QUESTIONS
    turns: list = []
    out = dict(brief(d), situation=list(d["situation"]), ask=d["ask"], first=texts[0] if texts else "", done=done, turns=turns, question=None,
               minimum=REPLY_MIN if texts else FIRST_MIN, asked=len(qs), questions=QUESTIONS)
    for q in qs:
        if q["reply"] is None:
            out["question"] = {"n": q["n"], "text": q["question"], "press": q["press"]}
            continue
        t = {"n": q["n"], "question": q["question"], "reply": q["reply"]}
        if done:   # the verdicts and the ready replies come after the last answer, never before
            t.update(held=q["held"], words=q["words"], why=q["why"], press=q["press"], model=d["replies"][q["slot"]] if d.get("replies") else SHAPE[q["slot"]])
        turns.append(t)
    if done:
        study = K.MODULES.get(d.get("study") or "")
        out.update(held=sum(1 for q in qs if q["held"]), model=d.get("model") or "",
                   study={"id": study["id"], "title": study["title"]} if study else None)
    return out


# ------------------------------------------------------------------------------------------- who may open what
def _decision(user, did):
    """The decision for an id: one of the eight, or "own:<case id>" for the caller's own case."""
    if not isinstance(did, str):
        return None, None
    if did in BY_ID:
        return BY_ID[did], None
    if did.startswith("own:") and user is not None:
        case = C.row_by_id(app_tables.own_cases, did[4:])
        if case is not None and case["user"] == user:
            b = case["body"] or {}
            return {"id": did, "title": case["title"] or "My case", "company": "", "role": "", "minutes": 10, "free": True, "photo": "ph-desk", "own": True,
                    "director": OWN_DIRECTOR, "situation": [p for p in (b.get("situation") or "").split("\n") if p.strip()],
                    "ask": b.get("decision") or "What do you recommend?", "study": ""}, case
    return None, None


def locked(d, user):
    """None = open. Otherwise "account" or "lifetime"."""
    if d["id"] == GUEST:
        return None
    if user is None:
        return "account"
    if d["free"] or Lifetime.unlocked(user, was_free=True):
        return None
    from . import Coach
    return None if Coach.assigned(user, "hostile", d["id"]) else "lifetime"      # a coach with lifetime access gave them this one


def _refuse(d, why):
    return dict(C.fail("Create a free account to open this one." if why == "account" else Lifetime.LOCKED_MESSAGE), locked=why, item=brief(d))


def _run(user, did, open_only=False):
    for r in app_tables.hostile_runs.search(tables.order_by("started", ascending=False), user=user, decision=did):
        if r["finished"] is None or not open_only:
            return r
    return None


def _own(st, case):
    st["own"] = case is not None
    return st


@anvil.server.callable
def hostile_list():
    """Public: the eight decisions, with a member's own results."""
    me = C.me()
    mine = {}
    if me is not None:
        for r in app_tables.hostile_runs.search(tables.order_by("started", ascending=True), user=me):
            o = mine.setdefault(r["decision"], {"times": 0, "best": None, "open": False, "asked": 0})
            if r["finished"] is None:
                o["open"], o["asked"] = True, len(r["texts"] or [])
            else:
                o["times"] += 1
                o["best"] = max(o["best"] or 0, int(r["held"] or 0))
    return C.ok(items=[dict(brief(d), locked=locked(d, me), mine=mine.get(d["id"])) for d in DECISIONS], signed_in=me is not None,
                rules=[{"rule": r[5]} for r in RULES], questions=QUESTIONS)


@anvil.server.callable
def hostile_open(decision_id, texts=None):
    """The member's latest run, or a visitor's own texts from their browser."""
    me = C.me()
    d, case = _decision(me, decision_id)
    if d is None:
        return C.fail("That decision doesn't exist.")
    if me is None:
        why = locked(d, None)
        return _refuse(d, why) if why else C.ok(state=state_of(d, clean_texts(texts)))
    run = _run(me, d["id"])
    why = locked(d, me)
    if why and (run is None or run["finished"] is None):
        return _refuse(d, why)    # a finished one stays readable for good
    return C.ok(state=_own(state_of(d, clean_texts(run["texts"] if run else [])), case))


@anvil.server.callable
def hostile_say(decision_id, text, at, texts=None):
    """Send one text: the decision (at = 0) or the reply to question `at`. A text that was already sent is never replaced: a second
    window that is behind gets the current state back."""
    me = C.me()
    d, _case = _decision(me, decision_id)
    if d is None:
        return C.fail("That decision doesn't exist.")
    why = locked(d, me)
    if why:
        return _refuse(d, why)
    at = C.whole(at, 0, QUESTIONS, -1)
    text = C.text(text, TEXT_MAX, multiline=True)
    need = REPLY_MIN if at else FIRST_MIN
    if at < 0:
        return C.fail("That question doesn't exist.")
    if len(text) < need:
        return C.fail("Write a little more first: at least %d characters." % need)
    if C.rate_limited("hostile", 90, 3600):
        return C.fail("That's a lot of answers in one hour. Take a break and come back.")
    if me is None:
        mine = clean_texts(texts)
        if len(mine) == at:
            mine.append(text)
        return C.ok(state=state_of(d, mine), texts=mine)
    return _say(me, decision_id, text, at)


@tables.in_transaction
def _say(me, did, text, at):
    from . import Learning
    from . import OwnCases
    d, case = _decision(me, did)
    if d is None:
        return C.fail("That decision doesn't exist.")
    left = OwnCases.contact_left([text]) if case is not None else ""
    if left:
        return C.fail("“%s” points at a real person or company. Replace it first." % left[:60])
    me["last_seen"] = C.now()      # a row that always exists: two first answers at the same moment can't both start a run
    run = _run(me, did, open_only=True)
    mine = clean_texts(run["texts"] if run else [])
    if len(mine) != at:
        st = _own(state_of(d, mine or clean_texts((_run(me, did) or {"texts": []})["texts"])), case)
        return C.ok(state=st, behind=True)
    mine.append(text)
    st = _own(state_of(d, mine), case)
    values = {"texts": mine, "updated": C.now(), "finished": C.now() if st["done"] else None, "held": st["held"] if st["done"] else None}
    if run is None:
        app_tables.hostile_runs.add_row(user=me, decision=did, own_case=case, started=C.now(), is_demo=False, **values)
    else:
        run.update(**values)
    if st["done"]:
        Learning.add_xp(me, 30, Learning.today())
    return C.ok(state=st)


@anvil.server.callable(require_user=True)
@tables.in_transaction
def hostile_again(decision_id):
    """Start over. A finished run stays in the history; an unfinished one is dropped."""
    me = C.require_user()
    d, case = _decision(me, decision_id)
    if d is None:
        return C.fail("That decision doesn't exist.")
    why = locked(d, me)
    if why:
        return _refuse(d, why)
    run = _run(me, d["id"], open_only=True)
    if run is not None:
        run.delete()
    return C.ok(state=_own(state_of(d, []), case))


@anvil.server.callable(require_user=True)
@tables.in_transaction
def hostile_keep(decision_id, texts):
    """After signing up: keep what a visitor wrote in this browser. Never replaces a run the member already has."""
    me = C.require_user()
    d = BY_ID.get(decision_id) if isinstance(decision_id, str) else None
    mine = clean_texts(texts)
    if d is None or locked(d, me) or not mine:
        return C.fail("There is nothing to save.")
    me["last_seen"] = C.now()
    if _run(me, d["id"]) is not None:
        return C.ok(saved=False)
    st = state_of(d, mine)
    app_tables.hostile_runs.add_row(user=me, decision=d["id"], own_case=None, texts=mine, started=C.now(), updated=C.now(), is_demo=False,
                                    finished=C.now() if st["done"] else None, held=st["held"] if st["done"] else None)
    return C.ok(saved=True)


def as_text(d, texts):
    """A finished run as plain text (for a coach the member releases it to, and for the member's own download)."""
    st = state_of(d, texts)
    out = [d["title"], "", st["first"], ""]
    for t in st["turns"]:
        out += ["Question %d: %s" % (t["n"], t["question"]), "", t["reply"], ""]
    return "\n".join(out).strip()
