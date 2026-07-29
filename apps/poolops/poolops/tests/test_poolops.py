import frappe
from frappe.tests.utils import FrappeTestCase

class TestPoolOps(FrappeTestCase):
    def test_pool_volume_calculation(self):
        doc = frappe.get_doc({
            "doctype": "Pool", "pool_name": "Test Pool Volume", "customer": self._customer(),
            "length_metres": 10, "width_metres": 4, "average_depth_metres": 1.5,
        })
        doc.validate()
        self.assertEqual(doc.volume_litres, 60000)

    def test_invoice_totals(self):
        invoice = frappe.get_doc({
            "doctype": "Pool Invoice", "customer": self._customer(), "invoice_date": frappe.utils.nowdate(),
            "tax_rate": 10, "items": [{"description": "Service", "quantity": 2, "rate": 50}],
        })
        invoice.validate()
        self.assertEqual(invoice.subtotal, 100)
        self.assertEqual(invoice.tax_amount, 10)
        self.assertEqual(invoice.grand_total, 110)

    def _customer(self):
        name = "PoolOps Test Customer"
        if not frappe.db.exists("Pool Customer", name):
            frappe.get_doc({"doctype":"Pool Customer", "customer_name":name}).insert(ignore_permissions=True)
        return name
