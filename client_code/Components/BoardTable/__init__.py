import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import BoardTableTemplate
from ... import cs, state

LEANS = {3: "Fully behind you", 2: "Behind you", 1: "Leaning in", 0: "Undecided", -1: "Doubtful", -2: "Against you", -3: "Firmly against you"}
VOTES = {"for": "Voted for", "against": "Voted against", "abstain": "Abstained"}


class BoardTable(BoardTableTemplate):
    """The boardroom table: six stakeholders who lean in or away as a decision goes on (theme/assets/cs-nd.js draws it,
    ND.stage keeps a plan drawing as the still version). Under the scene every seat is a real button with its name and
    where it stands in words; pressing one, or its person in the scene, says why they moved.

    table.seats = [{id, name, title, cares, lean, vote, log: [{round, d, why}]}]   (Boardroom.state_of)
    table.caption = the line under the seats before one is picked."""

    def __init__(self, **properties):
        self._seats: list = []
        self._picked = None
        self._scene = None
        self._shown = False
        self._caption = "Pick a seat to see why they stand there."
        super().__init__(**properties)
        self.seats_panel.add_event_handler("x-seat", self._seat_event)

    @property
    def seats(self):
        return self._seats

    @seats.setter
    def seats(self, value):
        self._seats = list(value or [])
        ids = [s["id"] for s in self._seats]
        if self._picked not in ids:
            self._picked = None
        self._draw()

    @property
    def caption(self):
        return self._caption

    @caption.setter
    def caption(self, value):
        self._caption = value or ""
        self._why()

    def _draw(self):
        self.seats_panel.items = [dict(s, words=VOTES.get(s.get("vote") or "") or LEANS[int(s.get("lean") or 0)],
                                       on=s["id"] == self._picked) for s in self._seats]
        self._why()
        if self._scene is not None:
            self._scene.set(cs.js(self._plain()))
            self._scene.select(self._picked)
        elif self._shown:
            self._mount()

    def _plain(self):
        return [{"id": s["id"], "name": s["name"], "title": s["title"], "lean": s.get("lean") or 0} for s in self._seats]

    def _why(self):
        n = self.dom_nodes
        s = next((x for x in self._seats if x["id"] == self._picked), None)
        n["why_name"].hidden = s is None
        if s is None:
            cs.set_text(n["why"], self._caption)
            return
        cs.set_text(n["why_name"], s["name"])
        log = s.get("log") or []
        if s.get("why"):
            text = s["why"]
        elif log:
            last = log[-1]
            text = "Round %d, %s: %s" % (last["round"], "moved towards you" if last["d"] > 0 else "moved away", last["why"])
        else:
            text = "Has not moved yet."
        cares = s.get("cares")
        cs.set_text(n["why"], text + (" Cares about: %s." % (cares[0].lower() + cares[1:]) if cares and cares != text else ""))

    def pick(self, seat_id):
        self._picked = None if self._picked == seat_id else seat_id
        key = state.focus_key()
        self._draw()
        state.refocus(self.seats_panel, key)

    def _seat_event(self, seat_id=None, **event_args):
        self.pick(seat_id)

    def _mount(self):
        if self._scene is None and self._seats and window.get("CSBoard"):
            self._scene = window.CSBoard.mount(self.dom_nodes["stage"], cs.js(self._plain()), anvil.js.report_exceptions(self.pick))

    @handle("", "show")
    def form_show(self, **event_args):
        self._shown = True
        self._mount()

    @handle("", "hide")
    def form_hide(self, **event_args):
        self._shown = False
        if self._scene is not None:
            self._scene.dispose()
            self._scene = None
