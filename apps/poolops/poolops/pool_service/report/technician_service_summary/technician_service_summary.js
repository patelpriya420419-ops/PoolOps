frappe.query_reports["Technician Service Summary"] = {
    filters: [
        {fieldname: "from_date", label: __("From Date"), fieldtype: "Date"},
        {fieldname: "to_date", label: __("To Date"), fieldtype: "Date"},
    ],
};
