"""Small files people download: a Word document (.docx), plain text and a calendar (.ics). No library needed.

    docx(name, blocks)   blocks = [(style, text)]; style: "title", "h", "p", "li" or "small"
    plain(name, text)
    ics(name, events)    events = [{"uid", "day" (date), "title", "text", "weekly" (bool)}], all-day entries
"""
import datetime as dt
import io
import re
import zipfile

import anvil

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
STYLES = {"title": (36, True, 200), "h": (24, True, 80), "p": (21, False, 100), "li": (21, False, 40), "small": (17, False, 60)}


def _x(s):
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", "", str(s or ""))
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def file_name(s, ext):
    s = re.sub(r"[^A-Za-z0-9]+", "-", str(s or "")).strip("-").lower()[:60]
    return (s or "document") + "." + ext


def docx(name, blocks):
    paras = []
    for style, text in blocks:
        size, bold, after = STYLES[style]
        for line in str(text or "").split("\n"):
            run = "<w:rPr>%s<w:sz w:val=\"%d\"/></w:rPr>" % ("<w:b/>" if bold else "", size)
            ind = "<w:ind w:left=\"360\" w:hanging=\"240\"/>" if style == "li" else ""
            paras.append("<w:p><w:pPr><w:spacing w:after=\"%d\"/>%s</w:pPr><w:r>%s<w:t xml:space=\"preserve\">%s%s</w:t></w:r></w:p>"
                         % (after, ind, run, "\u2022 " if style == "li" else "", _x(line)))
    ns = "xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\""
    head = "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>"
    body = ("%s<w:document %s><w:body>%s<w:sectPr><w:pgSz w:w=\"11906\" w:h=\"16838\"/><w:pgMar w:top=\"1000\" w:right=\"1100\" w:bottom=\"1000\" "
            "w:left=\"1100\" w:header=\"600\" w:footer=\"600\" w:gutter=\"0\"/></w:sectPr></w:body></w:document>" % (head, ns, "".join(paras)))
    styles = ("%s<w:styles %s><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii=\"Calibri\" w:hAnsi=\"Calibri\" w:cs=\"Calibri\"/>"
              "</w:rPr></w:rPrDefault></w:docDefaults></w:styles>" % (head, ns))
    types = ("%s<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"><Default Extension=\"rels\" "
             "ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"xml\" ContentType=\"application/xml\"/>"
             "<Override PartName=\"/word/document.xml\" ContentType=\"%s.main+xml\"/><Override PartName=\"/word/styles.xml\" "
             "ContentType=\"application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml\"/></Types>" % (head, DOCX))
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    pkg = "%s<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">%s</Relationships>"
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", pkg % (head, "<Relationship Id=\"r1\" Type=\"%s/officeDocument\" Target=\"word/document.xml\"/>" % rel))
        z.writestr("word/_rels/document.xml.rels", pkg % (head, "<Relationship Id=\"r1\" Type=\"%s/styles\" Target=\"styles.xml\"/>" % rel))
        z.writestr("word/document.xml", body)
        z.writestr("word/styles.xml", styles)
    return anvil.BlobMedia(DOCX, out.getvalue(), name=file_name(name, "docx"))


def plain(name, text):
    return anvil.BlobMedia("text/plain", ("\ufeff" + str(text or "")).replace("\n", "\r\n").encode("utf-8"), name=file_name(name, "txt"))


def _fold(line):
    """Calendar lines are at most 75 bytes long; a longer one goes on after a line break and a space."""
    out, cur = [], ""
    for ch in line:
        if len((cur + ch).encode("utf-8")) > 72:
            out.append(cur)
            cur = " "
        cur += ch
    return "\r\n".join(out + [cur])


def ics(name, events):
    def esc(s):
        return str(s or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//C-Suite Coach//EN", "CALSCALE:GREGORIAN"]
    for e in events:
        lines += ["BEGIN:VEVENT", "UID:%s@csuitecoach" % e["uid"], "DTSTAMP:" + stamp, "DTSTART;VALUE=DATE:" + e["day"].strftime("%Y%m%d"),
                  "DTEND;VALUE=DATE:" + (e["day"] + dt.timedelta(days=1)).strftime("%Y%m%d")]
        if e.get("weekly"):
            lines.append("RRULE:FREQ=WEEKLY")
        lines += ["SUMMARY:" + esc(e["title"]), "DESCRIPTION:" + esc(e.get("text")), "TRANSP:TRANSPARENT", "END:VEVENT"]
    text = "\r\n".join(_fold(l) for l in lines + ["END:VCALENDAR"]) + "\r\n"
    return anvil.BlobMedia("text/calendar", text.encode("utf-8"), name=file_name(name, "ics"))
