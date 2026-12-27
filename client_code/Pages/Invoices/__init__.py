from anvil import *
from anvil.js import window

from ._anvil_designer import InvoicesTemplate
from ... import cs, router, state


class Invoices(InvoicesTemplate):
    """#invoices: the coach's own details and every invoice; #invoices/new[/<client id>]; #invoices/<id>: the sheet to print (one A4 page).
    The server adds up in whole cents (Coach.add_up). The coach types every tax line; the app gives no tax advice."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.lines: list = []
        self.list_part.visible = self.new_part.visible = self.one_part.visible = False
        self.lines_panel.add_event_handler("x-typed", self._sum_later)
        self._wait = 0
        if args and args[0] != "new":
            self._one(args[0])
            return
        r = state.call("coach_invoices")
        if not r:
            router.go("coach")
            return
        self.d = r
        if args:
            self._new(args[1] if len(args) > 1 else None)
        else:
            self._list(r)

    def _list(self, r):
        s = r["seller"]
        for box, key, most in ((self.business_box, "business", 120), (self.address_box, "address", 400), (self.tax_box, "tax_ids", 300), (self.payment_box, "payment", 500), (self.prefix_box, "prefix", 8)):
            box.text = s[key]
            state.set_control_attr(box, "maxlength", str(most))
        self.next_box.text = str(r["next_no"])
        self.rows_panel.items = [{"title": "Invoice " + i["number"], "sub": "%s, %s" % ((i["client"] or "").split("\n")[0], cs.date(i["day"])), "href": "#invoices/" + i["id"],
                                  "state": "Void" if i["void"] else "%s %s" % (i["total"], i["currency"]), "dim": i["void"]} for i in r["items"]]
        self.empty.visible = not r["items"]
        self.list_part.visible = True

    @handle("details_button", "click")
    def details_button_click(self, **event_args):
        r = state.call("coach_details", {"business": self.business_box.text, "address": self.address_box.text, "tax_ids": self.tax_box.text, "payment": self.payment_box.text, "prefix": self.prefix_box.text},
                       self.next_box.text)
        if r:
            self.next_box.text = str(r["next_no"])
            state.toast("Saved. They go on every new invoice.", "ok")

    # ---------------------------------------------------------------- a new one
    def _new(self, link_id):
        r, n = self.d, self.dom_nodes
        if not r["seller"]["business"]:
            state.toast("Fill in your own details first.", "error")
            self._list(r)
            return
        cs.set_text(n["n_title"], "Invoice %s%04d" % (r["seller"]["prefix"], r["next_no"]))
        self.client_dd.items = [("Somebody who isn't in the app", None)] + [(c["label"], c["id"]) for c in r["clients"]]
        self.client_dd.selected_value = link_id if link_id in [c["id"] for c in r["clients"]] else None
        for box in (self.day_box, self.due_box):
            state.set_control_attr(box, "type", "date")
        self.day_box.text = cs.today()
        self.currency_box.text = str(state.store_get("invoice_currency") or "")
        state.set_control_attr(self.currency_box, "maxlength", "3")
        self.currency_box.placeholder = "CAD"
        state.set_control_attr(self.client_box, "maxlength", "400")
        state.set_control_attr(self.note_box, "maxlength", "400")
        for box, label in ((self.tax1_name, "Name of the first tax"), (self.tax1_rate, "Rate of the first tax in percent"), (self.tax2_name, "Name of the second tax"), (self.tax2_rate, "Rate of the second tax in percent")):
            state.set_control_attr(box, "aria-label", label)
            state.set_control_attr(box, "maxlength", "40")
            box.add_event_handler("change", self._sum_later)
        self._lines([{"text": "Coaching session", "qty": "1", "price": ""}])
        self.new_part.visible = True

    def _lines(self, items):
        self.lines = [dict(x, n=k + 1) for k, x in enumerate(items)]
        self.lines_panel.items = self.lines
        self.line_button.visible = len(items) < self.d["max_lines"]

    @handle("line_button", "click")
    def line_button_click(self, **event_args):
        self._lines([dict(x) for x in self.lines] + [{"text": "", "qty": "1", "price": ""}])

    def _taxes(self):
        return [{"name": a.text or "", "rate": b.text or ""} for a, b in ((self.tax1_name, self.tax1_rate), (self.tax2_name, self.tax2_rate)) if (a.text or "").strip() or (b.text or "").strip()]

    def _sent(self):
        return [{"text": x["text"], "qty": x["qty"], "price": x["price"]} for x in self.lines if x["price"]]

    def _sum_later(self, **event_args):
        """Adds up on the server a moment after the last key."""
        self._wait += 1
        mine = self._wait
        window.setTimeout(lambda: self._sum() if mine == self._wait else None, 500)

    def _sum(self):
        node = self.dom_nodes["sum"]
        if not self._sent():
            cs.set_text(node, "")
            return
        r = state.call_quiet("coach_sum", self._sent(), self._taxes())
        if r:
            cs.set_text(node, "Subtotal %s. %sTotal %s." % (r["subtotal"], "".join("%s %s. " % (t["name"], t["amount"]) for t in r["taxes"]), r["total"]) if r["ok"] else r["error"])

    @handle("make_button", "click")
    def make_button_click(self, **event_args):
        self.make_button.enabled = False
        try:
            r = state.call("coach_invoice_new", self.client_dd.selected_value, self.client_box.text or "", self._sent(), self._taxes(), self.currency_box.text or "", self.day_box.text, self.due_box.text or None,
                           self.note_box.text or "")
        finally:
            self.make_button.enabled = True
        if r:
            state.store_set("invoice_currency", r["invoice"]["currency"])
            router.go("invoices", r["invoice"]["id"])

    # ---------------------------------------------------------------- the sheet
    def _one(self, invoice_id):
        r = state.call("coach_invoice", invoice_id)
        if not r:
            router.go("invoices")
            return
        self._draw(r["invoice"])
        self.one_part.visible = True

    def _draw(self, i):
        self.inv = i
        b, s, n = i["body"], i["body"]["seller"], self.dom_nodes
        cs.title("Invoice " + i["number"])
        cs.set_text(n["biz"], s["business"])
        cs.set_text(n["addr"], "\n".join(x for x in (s["address"], s["tax_ids"]) if x))
        cs.set_text(n["no"], "Invoice " + i["number"] + (" (VOID)" if i["void"] else ""))
        cs.set_text(n["dates"], "Date: " + cs.date(i["day"], "long") + ("\nPay by: " + cs.date(i["due"], "long") if i["due"] else ""))
        cs.set_text(n["to"], b["client"])
        self.sheet_panel.items = b["lines"]
        self.sums_panel.items = [{"text": "Subtotal", "amount": b["subtotal"]}] * bool(b["taxes"]) + [{"text": "%s (%s%%)" % (t["name"], t["rate"]), "amount": t["amount"]} for t in b["taxes"]] + \
                                [{"text": "Total", "qty": "", "price": i["currency"], "amount": i["total"], "last": True}]
        self.pay_part.visible = bool(s["payment"])
        cs.set_text(n["pay"], s["payment"])
        cs.set_text(n["foot"], b["note"])
        self.void_button.visible = not i["void"]

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()

    @handle("void_button", "click")
    def void_button_click(self, **event_args):
        if confirm("Mark invoice %s as void? It stays in your list and its number stays used." % self.inv["number"], title="Void", buttons=[("Cancel", False), ("Mark it void", True)]):
            r = state.call("coach_invoice_void", self.inv["id"])
            if r:
                self._draw(r["invoice"])
