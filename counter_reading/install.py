import frappe

BILLING_ITEMS = ("A4 B/W", "A4 Color")

def ensure_billing_items():
    missing = [n for n in BILLING_ITEMS if not frappe.db.exists("Item", n)]
    if not missing:
        return
    group = "Services" if frappe.db.exists("Item Group", "Services") else "All Item Groups"
    if not frappe.db.exists("Item Group", group) or not frappe.db.exists("UOM", "Nos"):
        frappe.throw("Please complete the erpenxt setup wizard first")

    for name in BILLING_ITEMS:
            if not frappe.db.exists("Item", name):
                frappe.get_doc({
                    "doctype": "Item",
                    "item_code": name,
                    "item_name": name,
                    "item_group": group,
                    "stock_uom": "Nos",
                    "is_stock_item": 0,
                }).insert(ignore_permissions=True)

    
def after_install():
     if frappe.db.exists("Item Group", "All Item Groups") and frappe.db.exists("UOM", "Nos"):
          ensure_billing_items()