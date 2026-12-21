// Copyright (c) 2026, Mohanraj T S and contributors
// For license information, please see license.txt

function add_reading_ignore(frm) {
	frm.ignore_doctypes_on_cancel_all = frm.ignore_doctypes_on_cancel_all || [];
	if (!frm.ignore_doctypes_on_cancel_all.includes("Counter Reading")) {
		frm.ignore_doctypes_on_cancel_all.push("Counter Reading");
	}
}

frappe.ui.form.on("Sales Invoice", {
	refresh(frm) {
		add_reading_ignore(frm);
		setTimeout(() => add_reading_ignore(frm), 500);
	},
	onload_post_render(frm) {
		add_reading_ignore(frm);
	},
});