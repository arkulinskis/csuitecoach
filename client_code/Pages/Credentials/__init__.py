from anvil import *

from ._anvil_designer import CredentialsTemplate
from ... import cs, state


class Credentials(CredentialsTemplate):
    """#credentials: the member's certificates (my_credentials), the path to the Fellowship, and the Honour Roll
    opt-in (update_profile, saved at once)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = state.call("my_credentials")
        if not d:
            return
        valid = len([c for c in d["items"] if c["status"] == "valid"])
        self.hero.set(photo="ph-signing", title="Your credentials",
                      lead="Every credential has a public verification page on the Institute's register. Share the link, "
                           "print the certificate, or add it to LinkedIn. The Institute is this app's own: its certificates are not degrees "
                           "or accredited qualifications.",
                      meta=[["award", state.plural(valid, "credential")],
                            ["shield", "On the Honour Roll" if d["honour_roll"] else "Not on the Honour Roll"]])
        self.creds_panel.items = d["items"]
        self.empty.visible = not d["items"]
        self.creds_panel.visible = bool(d["items"])
        f = d["fellow"]
        self.dom_nodes["fellow_count"].textContent = "Achieved" if f["have"] else "%d of 3" % ((1 if f["core"] else 0) + f["roles"])
        self.path_panel.items = d["tracks"]
        self.honour_box.checked = d["honour_roll"]
        r = state.call("my_record")
        if r:
            self._record(r)

    # ---------------------------------------------------------------- the skill record (Record.py)
    def _record(self, r):
        self.rec = r
        n = self.dom_nodes
        n["rec_state"].textContent = "Open" if r["open"] else "Closed. Only you can see it"
        self.rec_open_box.checked = r["open"]
        self.rec_certs_box.checked, self.rec_cases_box.checked, self.rec_notes_box.checked = r["show"]["certs"], r["show"]["cases"], r["show"]["notes"]
        n["rec_look"].hidden = not r["token"]
        n["rec_look"].setAttribute("href", "#record/%s" % (r["token"] or ""))
        self.rec_copy_button.visible = r["open"]
        self.rec_new_button.visible = bool(r["token"])

    def _set_record(self, *args):
        r = state.call("record_set", *args)
        self._record(r or self.rec)
        return r

    @handle("rec_open_box", "change")
    def rec_open_box_change(self, **event_args):
        r = self._set_record(bool(self.rec_open_box.checked))
        if r:
            state.toast("Open. Anyone with the link can read it." if r["open"] else "Closed. The link shows nothing now.", "ok")

    def _parts(self):
        self._set_record(None, {"certs": bool(self.rec_certs_box.checked), "cases": bool(self.rec_cases_box.checked), "notes": bool(self.rec_notes_box.checked)})

    @handle("rec_certs_box", "change")
    def rec_certs_box_change(self, **event_args):
        self._parts()

    @handle("rec_cases_box", "change")
    def rec_cases_box_change(self, **event_args):
        self._parts()

    @handle("rec_notes_box", "change")
    def rec_notes_box_change(self, **event_args):
        self._parts()

    @handle("rec_copy_button", "click")
    def rec_copy_button_click(self, **event_args):
        cs.copy(cs.app_url("#record/" + self.rec["token"]))

    @handle("rec_new_button", "click")
    def rec_new_button_click(self, **event_args):
        if self._set_record(None, None, True):
            state.toast("New link made. The old one shows nothing now.", "ok")

    @handle("honour_box", "change")
    def honour_box_change(self, **event_args):
        on = self.honour_box.checked
        r = state.call("update_profile", None, None, on)
        if r:
            state.set_me(r["me"])
            state.toast("You're on the Honour Roll" if on else "Removed from the Honour Roll", "ok")
        else:
            self.honour_box.checked = not on
