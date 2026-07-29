import frappe
from frappe.utils import add_days, getdate, nowdate

FREQUENCY_DAYS = {"Weekly": 7, "Fortnightly": 14, "Monthly": 30}


def generate_upcoming_service_visits(days_ahead=14):
    """Create one pending visit per due active plan and move its next due date."""
    horizon = add_days(nowdate(), int(days_ahead))
    plans = frappe.get_all(
        "Service Plan",
        filters={"active": 1, "next_service_date": ["<=", horizon]},
        fields=["name", "customer", "pool", "technician", "next_service_date", "frequency", "service_fee"],
    )
    created = []
    for plan in plans:
        due_date = getdate(plan.next_service_date)
        existing = frappe.db.exists("Service Visit", {"service_plan": plan.name, "scheduled_date": due_date})
        if not existing:
            visit = frappe.get_doc({
                "doctype": "Service Visit",
                "service_plan": plan.name,
                "customer": plan.customer,
                "pool": plan.pool,
                "technician": plan.technician,
                "scheduled_date": due_date,
                "status": "Scheduled",
                "service_fee": plan.service_fee,
            }).insert(ignore_permissions=True)
            created.append(visit.name)
        interval = FREQUENCY_DAYS.get(plan.frequency, 7)
        frappe.db.set_value("Service Plan", plan.name, "next_service_date", add_days(due_date, interval))
    frappe.db.commit()
    return created


def mark_overdue_visits():
    frappe.db.sql(
        """UPDATE `tabService Visit`
           SET status='Overdue'
           WHERE status='Scheduled' AND scheduled_date < %s""",
        nowdate(),
    )
    frappe.db.commit()
