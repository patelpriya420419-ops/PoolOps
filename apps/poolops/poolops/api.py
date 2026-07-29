import frappe
from frappe import _
from frappe.utils import now_datetime, nowdate

@frappe.whitelist()
def get_dashboard_summary():
    return {
        "today_scheduled": frappe.db.count("Service Visit", {"scheduled_date": nowdate(), "status": ["in", ["Scheduled", "In Progress"]]}),
        "today_completed": frappe.db.count("Service Visit", {"scheduled_date": nowdate(), "status": "Completed"}),
        "unpaid_invoices": frappe.db.count("Pool Invoice", {"status": ["in", ["Unpaid", "Partly Paid", "Overdue"]]}),
    }

@frappe.whitelist()
def complete_visit(visit_name: str, notes: str | None = None):
    doc = frappe.get_doc("Service Visit", visit_name)
    doc.check_permission("write")
    if doc.status in ("Completed", "Cancelled"):
        frappe.throw(_("Visit is already {0}").format(doc.status.lower()))
    doc.status = "Completed"
    doc.completed_at = now_datetime()
    if notes:
        doc.technician_notes = notes
    doc.save()
    return {"name": doc.name, "status": doc.status, "completed_at": doc.completed_at}

@frappe.whitelist()
def create_invoice_from_visit(visit_name: str):
    visit = frappe.get_doc("Service Visit", visit_name)
    visit.check_permission("read")
    if visit.status != "Completed":
        frappe.throw(_("Only completed visits can be invoiced."))
    existing = frappe.db.exists("Pool Invoice", {"service_visit": visit.name})
    if existing:
        return frappe.get_doc("Pool Invoice", existing).as_dict()
    invoice = frappe.get_doc({
        "doctype": "Pool Invoice",
        "customer": visit.customer,
        "service_visit": visit.name,
        "invoice_date": nowdate(),
        "status": "Unpaid",
        "items": [{"description": "Pool service visit", "quantity": 1, "rate": visit.service_fee or 0}],
    })
    invoice.insert()
    return invoice.as_dict()
