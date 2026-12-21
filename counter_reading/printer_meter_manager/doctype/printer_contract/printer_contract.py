# Copyright (c) 2026, Mohanraj T S and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_link_to_form, add_months, getdate, formatdate

class PrinterContract(Document):

	def validate(self):
		if not self.machine_serial:
			return
		existing = frappe.db.get_value("Printer Contract", {"machine_serial" : self.machine_serial,  "enabled": 1, "name" : ["!=", self.name]}, "name")
		if existing:
			frappe.throw(_("Machine Serial {0} is already assigned to contract {1}").format(self.machine_serial, get_link_to_form("Printer Contract", existing)))

	def on_update(self):
		if self.enabled:
			self.create_install_movement()

	def create_install_movement(self):
		if not (self.machine_serial and self.asset_location):
			return

		asset = frappe.db.get_value("Asset", self.machine_serial, ["location", "docstatus"], as_dict=True, )

		if asset.docstatus != 1:
			frappe.throw(_("Asset {0} must be submitted first").format(self.machine_serial))

		if asset.location == self.asset_location:
			return

		is_install = not self.get("install_movement")

		if is_install:
			if not self.delivery_date:
				frappe.throw(_("Machine Delivery Date is Required"))
			movement_date = getdate(self.delivery_date)
		else:
			if not self.pullout_date:
				frappe.throw(_("Pullout date is required to move the asset"))
			movement_date = getdate(self.pullout_date)

		movement = frappe.get_doc({"doctype" : "Asset Movement", "purpose" : "Transfer", "transaction_date" : movement_date, "assets" : [{"asset" : self.machine_serial, "source_location" : asset.location, "target_location" : self.asset_location}],})
		movement.insert()
		movement.submit()

		if is_install:
			self.db_set("install_movement", movement.name)
			
		link = get_link_to_form("Asset Movement", movement.name)
		self.add_comment("Comment", _("Asset moved {0} → {1} on {2}. Asset Movement: {3}").format(asset.location, self.asset_location, formatdate(movement_date), link))
		frappe.msgprint(_("Asset Movement {0} created").format(link), alert=True)

			
def update_reading_schedule(contract_name):
	from counter_reading.printer_meter_manager.doctype.counter_reading.counter_reading import FREQ_MONTHS
	contract = frappe.db.get_value("Printer Contract",contract_name,["reading_frequency", "opening_reading_date"],as_dict=True)
	if not contract:
		return
	
	months = FREQ_MONTHS.get(contract.reading_frequency, 1)
	last = frappe.db.get_value("Counter Reading",{"printer_contract": contract_name, "docstatus": 1},["current_reading_date", "reading_type"],as_dict=True,order_by="current_reading_date desc, creation desc")
		
	if not last:
		last_date = None
		next_due = (add_months(contract.opening_reading_date, months)
		            if contract.opening_reading_date else None)
		
	elif last.reading_type == "Closing":
		last_date = last.current_reading_date
		next_due = None
		
	else:
		last_date = last.current_reading_date
		next_due = add_months(last.current_reading_date, months)
			
	frappe.db.set_value("Printer Contract",contract_name,{"last_reading_date": last_date,"next_reading_due_date": next_due},update_modified=False)   


	
	

	



