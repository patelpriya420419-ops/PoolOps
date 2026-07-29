import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, now_datetime


def calculate_consumable_amount(consumable):
	quantity = flt(consumable.get("quantity"))
	unit_cost = flt(consumable.get("unit_cost"))

	if quantity < 0 or unit_cost < 0:
		frappe.throw(_("Consumable quantity and cost cannot be negative."))

	return quantity * unit_cost


class ServiceVisit(Document):
	def validate(self):
		self._validate_pool_customer()
		if self.status == "Completed" and not self.completed_at:
			self.completed_at = now_datetime()


	def _validate_pool_customer(self):
		if self.pool and self.customer:
			owner = frappe.db.get_value("Pool", self.pool, "customer")
			if owner != self.customer:
				frappe.throw(_("The selected pool does not belong to this customer."))


	@frappe.whitelist()
	def calculate_total_charge(self):
		self._calculate_total_charge()

	@frappe.whitelist()
	def calculate_consumable_amount(self, row_name):
		row = next((row for row in self.consumables if row.name == row_name), None)
		if not row:
			frappe.throw(_("Consumable row {0} was not found.").format(row_name))

		row.amount = calculate_consumable_amount(row)
		self.calculate_consumable_total()

	@frappe.whitelist()
	def calculate_consumable_total(self):
		self.consumables_total = sum(
			flt(row.amount) for row in self.consumables
		)

		self._calculate_total_charge()

	def _calculate_total_charge(self):
		self.total_charge = flt(self.service_fee) + self.consumables_total
