from anvil import *

from ._anvil_designer import ReportPostTemplate


class ReportPost(ReportPostTemplate):
    """Asks for the reason of a report. Closes with the reason, or None."""

    def __init__(self, reasons=(), **properties):
        super().__init__(**properties)
        self.reason_dd.items = list(reasons)
        if reasons:
            self.reason_dd.selected_value = reasons[0]

    @handle("send_button", "click")
    def send_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=self.reason_dd.selected_value)

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self.raise_event("x-close-alert", value=None)
