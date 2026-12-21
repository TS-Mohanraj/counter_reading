# Copyright (c) 2026, Mohanraj T S and contributors
# For license information, please see license.txt
import frappe
from frappe import _
import math
from frappe.model.document import Document
from counter_reading.install import ensure_billing_items
from frappe.utils import getdate, formatdate, date_diff, get_link_to_form
from counter_reading.printer_meter_manager.doctype.printer_contract.printer_contract import update_reading_schedule

DAYS_PER_MONTH = 30
FREQ_MONTHS = {"Monthly": 1, "Bi-Monthly": 2, "Quarterly": 3}

def round_half_up(x):
	return math.floor(x + 0.5)

COUNTERS = [
    {"current": "current_bnw_reading_a4", "previous": "previous_bnw_reading_a4",
     "consumption": "current_consumption_bnw_a4", "prev_consumption": "previous_consumption_bnw_a4",
     "opening": "opening_reading_bnw_a4", "factor": 1},
    {"current": "current_color_reading_a4", "previous": "previous_color_reading_a4",
     "consumption": "current_consumption_color_a4", "prev_consumption": "previous_consumption_color_a4",
     "opening": "opening_reading_color_a4", "factor": 1},
    {"current": "current_bnw_reading_a3", "previous": "previous_bnw_reading_a3",
     "consumption": "current_consumption_bnw_a3", "prev_consumption": "previous_consumption_bnw_a3",
     "opening": "opening_reading_bnw_a3", "factor": 2},
    {"current": "current_color_reading_a3", "previous": "previous_color_reading_a3",
     "consumption": "current_consumption_color_a3", "prev_consumption": "previous_consumption_color_a3",
     "opening": "opening_reading_color_a3", "factor": 2},
    {"current": "current_bnw_reading_a5", "previous": "previous_bnw_reading_a5",
     "consumption": "current_consumption_bnw_a5", "prev_consumption": "previous_consumption_bnw_a5",
     "opening": "opening_reading_bnw_a5", "factor": 0.5},
    {"current": "current_color_reading_a5", "previous": "previous_color_reading_a5",
     "consumption": "current_consumption_color_a5", "prev_consumption": "previous_consumption_color_a5",
     "opening": "opening_reading_color_a5", "factor": 0.5},
]

@frappe.whitelist()
def get_contract_billing(contract):
	return frappe.db.get_value(
		"Printer Contract", contract,
		["free_copies_bnw", "free_copies_color", "excess_bnw_rate",
		 "excess_color_rate", "reading_frequency"],
		as_dict=True,
	)

@frappe.whitelist()
def get_previous_reading(contract):

	last = frappe.db.get_value("Counter Reading", {"printer_contract" : contract, "docstatus" : 1},
	                            ["current_reading_date"] + [c["current"] for c in COUNTERS] + [c["consumption"] for c in COUNTERS] , as_dict=True, order_by="current_reading_date desc, creation desc")

	data = {}
	if last:
		data["previous_reading_date"] = last.current_reading_date
		for c in COUNTERS:
			data[c["previous"]] = last.get(c["current"]) or 0
			data[c["prev_consumption"]] = last.get(c["consumption"]) or 0
		return data

	opening = frappe.db.get_value("Printer Contract", contract, ["opening_reading_date"] + [c["opening"] for c in COUNTERS], as_dict=True,)

	data["previous_reading_date"] = opening.opening_reading_date
	for c in COUNTERS:
		data[c["previous"]] = opening.get(c["opening"]) or 0
		data[c["prev_consumption"]] = 0
	return data

def link_amended_invoice(doc, method=None):
	if not doc.amended_from:
		return

	readings = frappe.get_all(
		"Counter Reading",
		filters={"sales_invoice": doc.amended_from, "docstatus": 1},
		pluck="name",
	)
	for name in readings:
		frappe.db.set_value("Counter Reading", name, "sales_invoice", doc.name, update_modified=False)
		frappe.get_doc("Counter Reading", name).add_comment(
			"Comment",
			_("Invoice {0} amended as {1}").format(
				doc.amended_from, get_link_to_form("Sales Invoice", doc.name)
			),
		)
class CounterReading(Document):

	def validate(self):
		self.clear_cancelled_invoice()
		self.set_previous_reading()
		self.validate_readings()
		self.calculate_consumption()
		self.calculate_billing()

	def clear_cancelled_invoice(self):
		if self.sales_invoice and frappe.db.get_value("Sales Invoice", self.sales_invoice, "docstatus") == 2:
			self.sales_invoice = None

	def set_previous_reading(self):
		if not self.printer_contract:
			return
		for field, value in get_previous_reading(self.printer_contract).items():
			self.set(field, value)

	def validate_readings(self):
		if not (self.current_reading_date and self.previous_reading_date):
			return
		
		if getdate(self.current_reading_date) <= getdate(self.previous_reading_date):
			frappe.throw(_("Current Reading Date {0} must be after Previous Reading Date {1}").format(
				formatdate(self.current_reading_date),
				formatdate(self.previous_reading_date)
			))

		if self.reading_type != "Closing":
			months = FREQ_MONTHS.get(frappe.db.get_value("Printer Contract", self.printer_contract, "reading_frequency"), 1)
			min_days = {1: 25 , 2:55, 3:85}.get(months, 25)
			days = date_diff(self.current_reading_date, self.previous_reading_date)

			if days < min_days:
				frappe.throw(_("Minimum {0} days required between readings. Current difference is {1} days").format(min_days, days))

		errors = []

		for c in COUNTERS:
			current = self.get(c["current"]) or 0
			previous = self.get(c["previous"]) or 0
			if current < previous:
				label = self.meta.get_label(c["current"])
				errors.append(_("{0}: {1} cannot be lower than previous reading {2}").format(label, current, previous))

		if errors:
			frappe.throw("<br>".join(errors), title=_("Invalid Readings"))

	def calculate_consumption(self):
		for c in COUNTERS:
			diff = (self.get(c["current"]) or 0) - (self.get(c["previous"]) or 0)
			self.set(c["consumption"], round_half_up(diff * c["factor"]))

	def calculate_billing(self):
		if not (self.printer_contract and self.current_reading_date and self.previous_reading_date):
			return
		contract = frappe.get_value("Printer Contract", self.printer_contract, ["free_copies_bnw", "free_copies_color", "excess_bnw_rate", "excess_color_rate", "reading_frequency"], as_dict=True,)

		self.no_of_days_consumed = date_diff(self.current_reading_date, self.previous_reading_date)
		period_day = FREQ_MONTHS.get(contract.reading_frequency, 1) * DAYS_PER_MONTH

		self.free_copies_bnw = contract.free_copies_bnw or 0
		self.free_copies_color = contract.free_copies_color or 0
		self.excess_bnw_rate = contract.excess_bnw_rate or 0
		self.excess_color_rate = contract.excess_color_rate or 0

		self.prorated_free_copies_bnw = round_half_up(self.free_copies_bnw * self.no_of_days_consumed / period_day)
		self.prorated_free_copies_color = round_half_up(self.free_copies_color * self.no_of_days_consumed / period_day)

		self.total_bnw_consumption = sum([self.get(c["consumption"]) or 0 for c in COUNTERS if "_bnw_" in c["consumption"]])
		self.total_color_consumption = sum([self.get(c["consumption"]) or 0 for c in COUNTERS if "_color_" in c["consumption"]])

		self.excess_bnw_copies = max(0, self.total_bnw_consumption - self.prorated_free_copies_bnw)
		self.excess_color_copies = max(0, self.total_color_consumption - self.prorated_free_copies_color)

		self.excess_bnw_amount = self.excess_bnw_copies * self.excess_bnw_rate
		self.excess_color_amount = self.excess_color_copies * self.excess_color_rate

	def on_submit(self):
		self.sync_invoice()
		update_reading_schedule(self.printer_contract)

	def get_invoice_items(self):
		items = []
		if self.excess_bnw_amount:
			items.append({
				"item_code": "A4 B/W",
				"qty": self.excess_bnw_copies,
				"rate": self.excess_bnw_rate
			})
		if self.excess_color_amount:
			items.append({
				"item_code": "A4 Color",
				"qty": self.excess_color_copies,
				"rate": self.excess_color_rate
			})
		return items

	def sync_invoice(self):
		invoice_name = self.sales_invoice
		if not invoice_name and self.amended_from:
			invoice_name = frappe.db.get_value("Counter Reading", self.amended_from , "sales_invoice")

		status = None
		if invoice_name and frappe.db.exists("Sales Invoice", invoice_name):
			status = frappe.get_value("Sales Invoice", invoice_name, "docstatus")
		else:
			invoice_name = None
		items = self.get_invoice_items()

		if not items:
			msg = _("No billable copies to Invoice")
			if status == 0:
				self.db_set("sales_invoice", None)
				if self.amended_from:
					frappe.db.set_value("Counter Reading", self.amended_from, "sales_invoice", None , update_modified = False)
				frappe.delete_doc("Sales Invoice", invoice_name)
				msg = _("Invoice {0} deleted as there are no billable copies").format(invoice_name)
			elif status == 1:
				msg = _("Invoice {0} cannot be deleted as it is already submitted").format(get_link_to_form("Sales Invoice", invoice_name))
			self.add_comment("Comment", msg)
			frappe.msgprint(msg, alert = True)
			return
		if status == 0:
			self.update_invoice(invoice_name, items)
		elif status == 1:
			frappe.throw(_("Invoice {0} is already submitted. Cancel the invoice first.").format(get_link_to_form("Sales Invoice", invoice_name)))
		elif status == 2:
			self.create_invoice(items, amended_from=invoice_name)
		else:
			self.create_invoice(items)

	def update_invoice(self, invoice_name, items):
		invoice = frappe.get_doc("Sales Invoice", invoice_name)
		invoice.set("items", [])
		for row in items:
			invoice.append("items", row)
		invoice.posting_date = self.current_reading_date
		invoice.save()
		self.db_set("sales_invoice", invoice.name)

		link = get_link_to_form("Sales Invoice", invoice.name)
		self.add_comment("Comment", _("Invoice {0} updated").format(link))
		frappe.msgprint(_("Invoice {0} updated").format(link), alert=True)

	def create_invoice(self, items , amended_from=None):
		ensure_billing_items()
		contract = frappe.get_doc("Printer Contract", self.printer_contract)
		company = frappe.get_value("Asset", contract.machine_serial, "company")

		invoice = frappe.get_doc({
			"doctype": "Sales Invoice",
			"customer": contract.customer_name,
			"company": company,
			"posting_date": self.current_reading_date,
			"set_posting_time": 1,
			"items": items,
			"amended_from": amended_from
		})
		invoice.insert()
		self.db_set("sales_invoice", invoice.name)


		link = get_link_to_form("Sales Invoice", invoice.name)
		if amended_from:
			self.add_comment("Comment", _("Invoice {0} amended from {1}").format(link, amended_from))
		else:
			self.add_comment("Comment", _("Invoice {0} created").format(link))

		frappe.msgprint(_("Invoice {0} created").format(link), alert=True)

	def on_cancel(self):
		if not self.sales_invoice:
			return
		status = frappe.get_value("Sales Invoice", self.sales_invoice, "docstatus")
		if status == 1:
			frappe.throw(_("Invoice {0} is already submitted. Cancel the invoice first, then cancel this reading.").format(self.sales_invoice))
		self.add_comment("Comment", _("Reading cancelled. Invoice {0} will be reused for the amended reading").format(self.sales_invoice))
		
		update_reading_schedule(self.printer_contract)
