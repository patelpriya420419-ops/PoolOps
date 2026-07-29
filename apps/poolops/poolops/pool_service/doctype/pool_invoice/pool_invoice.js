frappe.ui.form.on("Pool Invoice", {
  invoice_date(frm) {
    return frm.call("set_default_due_date");
  },

  tax_rate(frm) {
    return frm.call("calculate_invoice_amount_details");
  },

  amount_paid(frm) {
    return frm.call("calculate_payment_details");
  },
});

frappe.ui.form.on("Pool Invoice Item", {
  items_add(frm, cdt, cdn) {
    return frm.call("calculate_invoice_amount_details");
  },

  items_remove(frm, cdt, cdn) {
    return frm.call("calculate_invoice_amount_details");
  },

  quantity(frm, cdt, cdn) {
    return frm.call("calculate_item_amount", { row_name: cdn });
  },

  rate(frm, cdt, cdn) {
    return frm.call("calculate_item_amount", { row_name: cdn });
  },
});
