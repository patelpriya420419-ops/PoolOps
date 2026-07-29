import frappe
from frappe.utils import add_days, nowdate

ROLES = ["PoolOps Manager", "PoolOps Dispatcher", "PoolOps Technician", "PoolOps Accounts"]

def after_install():
    for role in ROLES:
        if not frappe.db.exists("Role", role):
            frappe.get_doc({"doctype": "Role", "role_name": role}).insert(ignore_permissions=True)
    frappe.db.commit()


def create_demo_data():
    """Idempotently create a compact demo dataset."""
    customer = _get_or_create("Pool Customer", "Demo Pool Customer", {
        "customer_name": "Demo Pool Customer",
        "email": "customer@example.com",
        "phone": "+61 400 000 000",
        "address_line_1": "10 Example Street",
        "suburb": "Adelaide",
        "state": "SA",
        "postcode": "5000",
        "status": "Active",
    })

    pool = _get_or_create("Pool", "Demo Backyard Pool", {
        "pool_name": "Demo Backyard Pool",
        "customer": customer.name,
        "pool_type": "Residential",
        "sanitiser_type": "Salt Water",
        "volume_litres": 45000,
        "status": "Active",
        "equipment": [
            {"equipment_type": "Pump", "brand": "DemoBrand", "model": "P100", "status": "Operational"},
            {"equipment_type": "Filter", "brand": "DemoBrand", "model": "F200", "status": "Operational"},
        ],
    })

    tech = _get_or_create("Pool Technician", "TECH-DEMO", {
        "technician_name": "Alex Technician",
        "email": "technician@example.com",
        "phone": "+61 400 111 111",
        "active": 1,
    })

    plan = _get_or_create("Service Plan", "PLAN-DEMO", {
        "plan_name": "Demo Weekly Service",
        "customer": customer.name,
        "pool": pool.name,
        "technician": tech.name,
        "frequency": "Weekly",
        "preferred_weekday": "Monday",
        "start_date": nowdate(),
        "next_service_date": add_days(nowdate(), 1),
        "service_fee": 95,
        "active": 1,
    })
    frappe.db.commit()
    return {"customer": customer.name, "pool": pool.name, "technician": tech.name, "plan": plan.name}


def _get_or_create(doctype, name, values):
    if frappe.db.exists(doctype, name):
        return frappe.get_doc(doctype, name)
    doc = frappe.get_doc({"doctype": doctype, "name": name, **values})
    doc.insert(ignore_permissions=True, set_name=name)
    return doc
