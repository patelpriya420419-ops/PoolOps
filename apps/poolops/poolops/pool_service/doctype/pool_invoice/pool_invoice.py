import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, flt


class PoolInvoice(Document):
    def validate(self):
        self.apply_business_rules()

    @frappe.whitelist()
    def set_default_due_date(self):
        self._set_default_due_date()

    @frappe.whitelist()
    def calculate_item_amount(self, row_name):
        row = next((row for row in self.items if row.name == row_name), None)
        if not row:
            frappe.throw(_("Invoice item row {0} was not found.").format(row_name))

        self._calculate_item_amount(row)
        self._calculate_totals_and_payment()

    @frappe.whitelist()
    def calculate_invoice_amount_details(self):
        self._calculate_totals_and_payment()

    @frappe.whitelist()
    def calculate_payment_details(self):
        self._calculate_payment_details()

    def apply_business_rules(self):
        self._set_default_due_date()
        self._calculate_item_totals()
        self._calculate_payment_details()

    def _set_default_due_date(self):
        if not self.due_date and self.invoice_date:
            self.due_date = add_days(self.invoice_date, 14)

    def _calculate_item_totals(self):
        for row in self.items:
            self._calculate_item_amount(row)

        self._calculate_totals_from_amounts()

    def _calculate_item_amount(self, row):
        quantity = flt(row.quantity)
        rate = flt(row.rate)

        if quantity < 0 or rate < 0:
            frappe.throw(_("Invoice quantity and rate cannot be negative."))

        row.amount = quantity * rate

    def _calculate_totals_from_amounts(self):
        subtotal = sum(flt(row.amount) for row in self.items)
        self.subtotal = subtotal
        self.tax_amount = subtotal * flt(self.tax_rate) / 100
        self.grand_total = subtotal + self.tax_amount

    def _calculate_totals_and_payment(self):
        self._calculate_totals_from_amounts()
        self._calculate_payment_details()

    def _calculate_payment_details(self):
        amount_paid = flt(self.amount_paid)
        if amount_paid < 0:
            frappe.throw(_("Amount paid cannot be negative."))

        self.balance_due = max(flt(self.grand_total) - amount_paid, 0)
        self._update_payment_status()

    def _update_payment_status(self):
        if self.docstatus == 0 and self.status not in ("Cancelled",):
            if self.balance_due == 0 and self.grand_total > 0:
                self.status = "Paid"
            elif flt(self.amount_paid) > 0:
                self.status = "Partly Paid"
