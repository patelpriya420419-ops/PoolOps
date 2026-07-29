import frappe
from frappe import _

def execute(filters=None):
    filters = filters or {}
    columns = [
        {"label": _("Technician"), "fieldname": "technician", "fieldtype": "Link", "options": "Pool Technician", "width": 180},
        {"label": _("Visits"), "fieldname": "visits", "fieldtype": "Int", "width": 100},
        {"label": _("Completed"), "fieldname": "completed", "fieldtype": "Int", "width": 100},
        {"label": _("Total Charges"), "fieldname": "total_charges", "fieldtype": "Currency", "width": 130},
    ]
    conditions = []
    values = {}
    if filters.get("from_date"):
        conditions.append("scheduled_date >= %(from_date)s")
        values["from_date"] = filters["from_date"]
    if filters.get("to_date"):
        conditions.append("scheduled_date <= %(to_date)s")
        values["to_date"] = filters["to_date"]
    where = " AND " + " AND ".join(conditions) if conditions else ""
    data = frappe.db.sql(f"""
        SELECT technician, COUNT(*) visits,
          SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) completed,
          SUM(COALESCE(total_charge, 0)) total_charges
        FROM `tabService Visit`
        WHERE COALESCE(technician, '') != '' {where}
        GROUP BY technician ORDER BY visits DESC
    """, values=values, as_dict=True)
    chart = {"data": {"labels": [d.technician for d in data], "datasets": [{"name": _("Completed"), "values": [d.completed for d in data]}]}, "type": "bar"}
    return columns, data, None, chart
