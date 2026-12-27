from anvil import *

from ._anvil_designer import SheetRowTemplate
from ... import cs

WORDS = {"saw": "You saw it", "partly": "You saw part of it", "missed": "You missed it"}


class SheetRow(SheetRowTemplate):
    """A statement in the list of #numbers. item = Numbers.brief + {locked, mine}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        d, n = self.item, self.dom_nodes
        mine = d.get("mine")
        n["a"].setAttribute("href", "#numbers/" + d["id"])
        cs.set_text(n["t"], d["title"])
        cs.set_text(n["w"], "%s. %s." % (d["company"], d["what"]))
        cs.set_text(n["go"], "Needs an account" if d["locked"] == "account" else "Lifetime access" if d["locked"] == "lifetime" else WORDS.get(mine.get("rating") or "", "Answered") if mine else "Read it")
