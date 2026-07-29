function calculate_total_charge(frm) {
  return frm.call("calculate_total_charge");
}

function calculate_consumable_amount(frm, cdn) {
  return frm.call("calculate_consumable_amount", { row_name: cdn});
}

function calculate_consumable_total(frm) {
  return frm.call("calculate_consumable_total");
}

frappe.ui.form.on("Service Visit", {
  setup(frm) {
    frm.set_query("pool", () => {
      console.log("[Service Visit] Filtering pools", {
        customer: frm.doc.customer,
      });

      return {
        filters: {
          customer: frm.doc.customer,
        },
      };
    });
    frm.set_query("service_plan", () => {
      console.log("[Service Visit] Filtering service plans", {
        pool: frm.doc.pool,
      });

      return {
        filters: {
          pool: frm.doc.pool,
        },
      };
    });
  },

  refresh(frm) {
    if (
      !frm.is_new() &&
      frm.doc.status !== "Completed" &&
      frm.doc.status !== "Cancelled"
    ) {
      frm.add_custom_button(__("Complete Visit"), () => {
        frappe.call({
          method: "poolops.api.complete_visit",
          args: { visit_name: frm.doc.name },
          callback: () => frm.reload_doc(),
        });
      });
    }
    if (!frm.is_new() && frm.doc.status === "Completed") {
      frm.add_custom_button(__("Create Invoice"), () => {
        frappe.call({
          method: "poolops.api.create_invoice_from_visit",
          args: { visit_name: frm.doc.name },
          callback: (r) =>
            frappe.set_route("Form", "Pool Invoice", r.message.name),
        });
      });
    }
  },

  service_fee(frm) {
    return calculate_total_charge(frm);
  },

});

frappe.ui.form.on("Visit Consumable", {
  consumables_add(frm, cdt, cdn) {
    return calculate_consumable_total(frm);
  },

  consumables_remove(frm, cdt, cdn) {
    return calculate_consumable_total(frm);
  },

  quantity(frm, cdt, cdn) {
    return calculate_consumable_amount(frm, cdn);
  },

  unit_cost(frm, cdt, cdn) {
    return calculate_consumable_amount(frm, cdn);
  },
});
