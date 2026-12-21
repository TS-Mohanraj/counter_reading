// Copyright (c) 2026, Mohanraj T S and contributors
// For license information, please see license.txt

const COUNTERS = [
    { current: "current_bnw_reading_a4", previous: "previous_bnw_reading_a4", consumption: "current_consumption_bnw_a4", prev_consumption: "previous_consumption_bnw_a4", factor: 1 },
    { current: "current_color_reading_a4", previous: "previous_color_reading_a4", consumption: "current_consumption_color_a4", prev_consumption: "previous_consumption_color_a4", factor: 1 },
    { current: "current_bnw_reading_a3", previous: "previous_bnw_reading_a3", consumption: "current_consumption_bnw_a3", prev_consumption: "previous_consumption_bnw_a3", factor: 2 },
    { current: "current_color_reading_a3", previous: "previous_color_reading_a3", consumption: "current_consumption_color_a3", prev_consumption: "previous_consumption_color_a3", factor: 2 },
    { current: "current_bnw_reading_a5", previous: "previous_bnw_reading_a5", consumption: "current_consumption_bnw_a5", prev_consumption: "previous_consumption_bnw_a5", factor: 0.5 },
    { current: "current_color_reading_a5", previous: "previous_color_reading_a5", consumption: "current_consumption_color_a5", prev_consumption: "previous_consumption_color_a5", factor: 0.5 },
];

const DAYS_PER_MONTH = 30;
const FREQ_MONTHS = { "Monthly": 1, "Bi-Monthly": 2, "Quarterly": 3 };
const roundHalfUp = (x) => Math.floor(x + 0.5);

function recalc_billing(frm) {
    const info = frm.contract_info;
    if (!info || !frm.doc.current_reading_date || !frm.doc.previous_reading_date) return;

    const v = (f) => frm.doc[f] || 0;
    const days = frappe.datetime.get_diff(frm.doc.current_reading_date, frm.doc.previous_reading_date);
    const periodDays = (FREQ_MONTHS[info.reading_frequency] || 1) * DAYS_PER_MONTH;

    const totalBnw = COUNTERS.filter((c) => c.consumption.includes("_bnw_"))
        .reduce((s, c) => s + v(c.consumption), 0);
    const totalColor = COUNTERS.filter((c) => c.consumption.includes("_color_"))
        .reduce((s, c) => s + v(c.consumption), 0);

    const proratedBnw = roundHalfUp((info.free_copies_bnw || 0) * days / periodDays);
    const proratedColor = roundHalfUp((info.free_copies_color || 0) * days / periodDays);

    const excessBnw = Math.max(0, totalBnw - proratedBnw);
    const excessColor = Math.max(0, totalColor - proratedColor);

    Object.assign(frm.doc, {
        no_of_days_consumed: days,
        free_copies_bnw: info.free_copies_bnw || 0,
        free_copies_color: info.free_copies_color || 0,
        excess_bnw_rate: info.excess_bnw_rate || 0,
        excess_color_rate: info.excess_color_rate || 0,
        prorated_free_copies_bnw: proratedBnw,
        prorated_free_copies_color: proratedColor,
        total_bnw_consumption: totalBnw,
        total_color_consumption: totalColor,
        excess_bnw_copies: excessBnw,
        excess_color_copies: excessColor,
        excess_bnw_amount: excessBnw * (info.excess_bnw_rate || 0),
        excess_color_amount: excessColor * (info.excess_color_rate || 0),
    });
    frm.refresh_fields();
}

function recalc(frm) {
    COUNTERS.forEach((c) => {
        const current = frm.doc[c.current];
        const previous = frm.doc[c.previous] || 0;
        frm.doc[c.consumption] = current ? roundHalfUp((current - previous) * c.factor) : 0;
    });
    frm.refresh_fields(COUNTERS.map((c) => c.consumption));
    recalc_billing(frm);
}

function load_contract_info(frm, done) {
    if (!frm.doc.printer_contract) return;
    frappe.call({
        method: "counter_reading.printer_meter_manager.doctype.counter_reading.counter_reading.get_contract_billing",
        args: { contract: frm.doc.printer_contract },
        callback(r) {
            frm.contract_info = r.message;
            if (done) done();
        },
    });
}

const handlers = {
    printer_contract(frm) {
        if (!frm.doc.printer_contract) return;
        frappe.call({
            method: "counter_reading.printer_meter_manager.doctype.counter_reading.counter_reading.get_previous_reading",
            args: { contract: frm.doc.printer_contract },
            callback(r) {
                const m = r.message;
                if (!m) return;
                
                frm.doc.previous_reading_date = m.previous_reading_date;
                COUNTERS.forEach((c) => {
                    const prev = m[c.previous] || 0;
                    frm.doc[c.previous] = prev;
                    frm.doc[c.current] = prev;
                    frm.doc[c.prev_consumption] = m[c.prev_consumption] || 0; 
            });

            frm.dirty();
            frm.refresh_fields();
            load_contract_info(frm, () => recalc(frm));
            },
        });
    },
    refresh(frm) {
        if (frm.is_new() && frm.doc.amended_from && frm.doc.sales_invoice) {
			frm.set_value("sales_invoice", "");
		}
        if (frm.doc.docstatus === 0) {
            load_contract_info(frm, () => recalc(frm));
        }
    },
    current_reading_date(frm) {
        recalc(frm);
        if (frm.doc.reading_type === "Closing") return;

        if (!frm.doc.current_reading_date || !frm.doc.previous_reading_date || !frm.contract_info) return;

        const months = FREQ_MONTHS[frm.contract_info.reading_frequency] || 1;
        const minDays = { 1: 25, 2: 55, 3: 85 }[months] || 25;

        const days = frappe.datetime.get_diff(frm.doc.current_reading_date,frm.doc.previous_reading_date);

        if (days < minDays) {
            frappe.throw(`Minimum ${minDays} days required between readings. Current difference is ${days} days.`);
        }
    },
};

COUNTERS.forEach((c) => {
    handlers[c.current] = function (frm) {
        recalc(frm);
    };
});

frappe.ui.form.on("Counter Reading", handlers);