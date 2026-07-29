import frappe

def service_visit_on_update(doc, method=None):
    if doc.has_value_changed("status") and doc.status == "Completed":
        frappe.publish_realtime(
            "poolops_visit_completed",
            {"name": doc.name, "customer": doc.customer, "pool": doc.pool},
            after_commit=True,
        )
