from anvil import *

from ._anvil_designer import ExampleStepTemplate


class ExampleStep(ExampleStepTemplate):
    """One numbered step of a module's worked example. item = {n, text}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        self.dom_nodes["n"].textContent = str(i.get("n") or "")
        self.dom_nodes["text"].textContent = i.get("text") or ""
