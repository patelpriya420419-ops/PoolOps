import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate

class ServicePlan(Document):
    def validate(self):
        if getdate(self.next_service_date) < getdate(self.start_date):
            frappe.throw(_("Next service date cannot be before the start date."))
        if self.pool and self.customer:
            pool_customer = frappe.db.get_value("Pool", self.pool, "customer")
            if pool_customer != self.customer:
                frappe.throw(_("The selected pool does not belong to this customer."))
