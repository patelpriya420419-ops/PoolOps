import frappe
from frappe import _
from frappe.model.document import Document

class Pool(Document):
    def validate(self):
        for field in ("length_metres", "width_metres", "average_depth_metres", "volume_litres"):
            value = self.get(field)
            if value is not None and value < 0:
                frappe.throw(_("Pool measurements cannot be negative."))
        if not self.volume_litres and self.length_metres and self.width_metres and self.average_depth_metres:
            self.volume_litres = self.length_metres * self.width_metres * self.average_depth_metres * 1000
