"""Finds names, companies, places to check, email addresses, phone numbers and links in a text, and replaces them. Runs in the BROWSER:
the original text is never sent to the server and never stored (page Mine, "Bring my own case"). Plain Python, no Anvil, so
tools/testing/test_server.py tests it too.

    find(texts)          -> [{"found": "Anna Berg", "kind": "person", "count": 3}] in the order they appear
    suggest(items)       -> the same items with "to": "Person A", "Company B", "a place", "[email]"
    replace(text, items) -> the text with every item replaced (longest first, whole words only)
Rules can't know every name: the page always asks the person to read the result.
"""
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
LINK = re.compile(r"(?:https?://|www\.)[^\s,;)]+", re.IGNORECASE)
PHONE = re.compile(r"(?<![\w.,])\+?\(?\d{1,4}\)?(?:[\s./-]\(?\d{2,4}\)?){2,5}(?![\w%])")
YEARS = re.compile(r"^(?:(?:19|20)\d\d\D+)*(?:19|20)\d\d$")
SPEAKS = re.compile(r"^\s+(?:said|says|told|tells|thinks|thought|wants|wanted|agrees|agreed|disagrees|asked|asks|called|calls|believes|refuses|refused|knows|resigned|quit|left|joined|runs|ran|leads|led|"
                    r"insists|argues|suggested|suggests|proposed|promised|complained|denied|and [A-Z]\w+ (?:said|think|want|agree|both))\b")
UP = "A-ZÀ-ÖØ-ÞĀĂĄĆĈĊČĎĐĒĔĖĘĚĜĞĠĢĤĦĨĪĬĮİĴĶĹĻĽĿŁŃŅŇŌŎŐŒŔŖŘŚŜŞŠŢŤŦŨŪŬŮŰŲŴŶŸŹŻŽ"
L = "\\wÀ-ÖØ-öø-ɏ"          # letters: a browser's own \\w knows only a to z
WORD = "(?<![" + L + "])[" + UP + "][" + L + "'’&-]*"
SUFFIX = "Inc|Incorporated|Ltd|Limited|LLC|LLP|PLC|plc|Corp|Corporation|GmbH|AG|SA|SAS|SARL|SIA|AS|AB|Oy|BV|NV|KG|SpA|Srl|Pty|Co|Company|Group|Holdings|Partners|Bank|Industries|Technologies|Systems|Capital|Ventures|Metals|Foods|Motors|Labs|Laboratories|Software|Logistics|Pharma|Energy|Airlines|Insurance|Consulting|Services|Solutions|Media|Stores|Hotels|Electric|Manufacturing|International|Brothers|Clinic|Hospital|University|Chemicals|Steel|Plastics|Packaging|Printing|Textiles|Retail|Studios|Agency|Associates"
COMPANY = re.compile(r"(?:" + WORD + r"\s+(?:&\s+|and\s+)?){1,3}(?:" + SUFFIX + r")\b\.?")
TITLED = re.compile(r"\b(?:Mr|Mrs|Ms|Mx|Dr|Prof|Sir|Madam|Monsieur|Madame|Mme|Herr|Frau)\.?\s+(" + WORD + r"(?:\s+" + WORD + r")?)")
RUN = re.compile(WORD + r"(?:\s+" + WORD + r")*")
HINT_COMPANY = re.compile(r"\b(?:at|for|from|join(?:ed|ing)?|acquir(?:e|ed|ing)|buy(?:ing)?|bought|customer|supplier|client|competitor|vendor|company|firm|called),?\s+$", re.IGNORECASE)
HINT_PLACE = re.compile(r"\b(?:in|near|to)\s+$", re.IGNORECASE)
# words that start with a capital for another reason
COMMON = set("""i i'm i'll i've i'd ceo cfo coo cto cio ciso chro cmo cpo cro vp svp evp hr it pr r&d qa ai erp crm kpi okr okrs roi irr npv ebitda gdpr sox ipo ma uk us usa eu un
monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december
q1 q2 q3 q4 board chair chairman director directors manager head finance sales marketing operations legal procurement engineering product english french german spanish italian russian latvian
european american british christmas easter excel powerpoint word ok yes no the a an and or but if when then so we you he she they it my our your his her their this that these those there here
person company place person's company's not is are was were what who why how where which some all one two three four five six seven eight nine ten first second third last next after before
mr mrs ms mx dr prof sir madam monsieur madame mme herr frau today tomorrow yesterday now please also still only just even because although while since until during another each every many most both either neither nobody everybody someone however
in on at for from with by to of as do does did can could should would will may might must let let's its""".split())
KINDS = [("person", "A person"), ("company", "A company"), ("place", "A place"), ("contact", "Contact details"), ("keep", "Leave it as it is")]


def _start(text, i):
    """True when position i begins a sentence, a line or a list item: a capital there means nothing."""
    j = i - 1
    while j >= 0 and text[j] in " \t\"'“”‘’(-*•":
        j -= 1
    return j < 0 or text[j] in ".!?:\n"


def _add(found, name, kind):
    name = name.strip().rstrip(".,;:'’-")
    for end in ("'s", "’s"):
        if name.endswith(end):
            name = name[:-2]
    if len(name) < 2:
        return
    old = found.get(name)
    if old is None:
        found[name] = {"found": name, "kind": kind, "count": 0}
    elif old["kind"] == "place" and kind in ("person", "company"):
        old["kind"] = kind


def find(texts):
    texts = [str(t or "") for t in texts]
    found = {}
    for text in texts:
        for rx in (EMAIL, LINK):
            for m in rx.finditer(text):
                _add(found, m.group(0), "contact")
        for m in PHONE.finditer(text):
            if phone(m.group(0)):
                _add(found, m.group(0), "contact")
    for text in texts:
        clean = LINK.sub(lambda m: " " * len(m.group(0)), EMAIL.sub(lambda m: " " * len(m.group(0)), text))
        for m in COMPANY.finditer(clean):
            words = m.group(0).split()
            while len(words) > 2 and words[0].lower() in COMMON:
                words = words[1:]
            if words[0].lower() not in COMMON:
                _add(found, " ".join(words), "company")
        for m in TITLED.finditer(clean):
            _add(found, m.group(1), "person")
        for m in RUN.finditer(clean):
            words = m.group(0).split()
            first = _start(clean, m.start())
            before = clean[max(0, m.start() - 24):m.start()]
            while words and words[0].lower().rstrip("'’s") in COMMON or words and words[0].lower() in COMMON:
                words = words[1:]
                first = False
            while words and words[-1].lower() in COMMON:
                words = words[:-1]
            if not words:
                continue
            name = " ".join(words)
            longer = [k for k in found if name != k and re.search(_rx(name), k)]
            after = clean[m.end():m.end() + 40]
            if first and len(words) == 1 and not longer and not name.isupper() and not _again(name, texts) and not SPEAKS.search(after):
                continue          # the first word of a sentence, and nowhere else with a capital
            kind = "person"
            if longer:
                kind = found[longer[0]]["kind"]       # "Berg" after "Anna Berg": the same person
            elif re.search(r"['’]s$", m.group(0)) and re.match(r"\s+(?:board|staff|shares?|customers?|products?|prices?|office|headquarters)\b", after):
                kind = "company"
            elif HINT_COMPANY.search(before) or name.isupper():
                kind = "company"
            elif HINT_PLACE.search(before) and len(words) == 1:
                kind = "place"
            _add(found, name, kind)
    items = []
    for name in found:
        item = found[name]
        item["count"] = sum(len(re.findall(_rx(name), t)) for t in texts)
        if item["count"]:
            items.append(item)
    # a first name alone that also appears in a full name is the same person: listed, right after it
    order = {i["found"]: min([t.find(i["found"]) + n * 100000 for n, t in enumerate(texts) if i["found"] in t] or [0]) for i in items}
    items.sort(key=lambda i: order[i["found"]])
    return items


def phone(s):
    return len(re.sub(r"\D", "", s)) >= 9 and not YEARS.match(s.strip())


def _again(name, texts):
    """Does this word appear with a capital somewhere that isn't the start of a sentence?"""
    for t in texts:
        for m in re.finditer(_rx(name), t):
            if not _start(t, m.start()):
                return True
    return False


def _rx(name):
    left = "(?<![" + L + "])" if name[:1].isalnum() else ""
    return left + re.escape(name) + "(?![" + L + "])"


def _letter(n):
    out = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(65 + r) + out
    return out


def suggest(items):
    """Fills in "to". Two items that share a name (Anna Berg, Berg) get the same letter."""
    seen = {"person": [], "company": [], "place": []}
    for item in items:
        kind = item["kind"]
        if kind == "contact":
            item["to"] = "[removed]"
        elif kind == "keep":
            item["to"] = item["found"]
        else:
            words = set(w.lower() for w in item["found"].split() if len(w) > 2 and w.rstrip(".") not in SUFFIX.split("|"))
            same = None
            for i in range(len(seen[kind])):
                if words & seen[kind][i]:
                    same = i
                    seen[kind][i] = seen[kind][i] | words
                    break
            if same is None:
                seen[kind].append(words)
                same = len(seen[kind]) - 1
            item["to"] = {"person": "Person ", "company": "Company ", "place": "Place "}[kind] + _letter(same)
    return items


def replace(text, items):
    text = str(text or "")
    todo = sorted([i for i in items if i["kind"] != "keep"], key=lambda i: -len(i["found"]))
    if not todo:
        return text
    to = {i["found"]: i["to"] for i in todo}
    return re.sub("|".join(_rx(i["found"]) for i in todo), lambda m: to[m.group(0)], text)
