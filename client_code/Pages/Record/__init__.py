import anvil.server
from anvil import *

from ._anvil_designer import RecordTemplate
from ... import cs


class Record(RecordTemplate):
    """#record/<token>: a member's skill record (server_code/Record.py), open only while they keep it open. Switches are on #credentials."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        r = anvil.server.call("get_record", args[0] if args else "")
        found, n = bool(r.get("found")), self.dom_nodes
        self.sheet.visible, self.gone.visible = found, not found
        n["own"].hidden = not (found and r["mine"])
        if not found:
            return
        cs.title(r["record"]["name"])
        cs.set_text(n["own"], "This is your record as others see it." if r["open"] else "Only you can see this page. It is closed for everybody else until you open it under Credentials.")
        self.sheet.draw(r["record"])
