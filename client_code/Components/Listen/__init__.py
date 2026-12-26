import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import ListenTemplate
from ... import cs, state


class Listen(ListenTemplate):
    """Listen to a text on the page, read by the device's own voice (theme/assets/cs-listen.js). The page sets
    listen.source = a function that returns the elements to read, in order. Hidden where the browser can't speak."""

    def __init__(self, **properties):
        self.source = None
        self._state = "idle"
        super().__init__(**properties)
        self.speed.items = [("Normal speed", 1.0), ("A little faster", 1.2), ("Fast", 1.45), ("Slower", 0.85)]
        self.speed.selected_value = 1.0
        state.set_control_attr(self.speed, "aria-label", "Reading speed")
        self.stop_button.visible = False
        self.visible = bool(window.get("CSListen") and window.CSListen.ok())

    @handle("play_button", "click")
    def play_button_click(self, **event_args):
        if self._state in ("playing", "paused"):
            window.CSListen.toggle()
            return
        nodes = self.source() if self.source else []
        window.CSListen.start(nodes, self.speed.selected_value, anvil.js.report_exceptions(self._on))

    @handle("stop_button", "click")
    def stop_button_click(self, **event_args):
        window.CSListen.stop()

    @handle("speed", "change")
    def speed_change(self, **event_args):
        window.CSListen.rate(self.speed.selected_value)

    def _on(self, what, i, count):
        self._state = "idle" if what == "done" else what
        self.play_button.text = {"playing": "Pause", "paused": "Go on"}.get(what, "Listen")
        self.stop_button.visible = what != "done"
        cs.set_text(self.dom_nodes["where"], "Paragraph %d of %d" % (int(i) + 1, int(count)) if what != "done" else "")

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self._state != "idle":
            window.CSListen.stop()
