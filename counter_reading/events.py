def ignore_reading_link(doc, method=None):
	existing = tuple(doc.get("ignore_linked_doctypes") or ())
	if "Counter Reading" not in existing:
		doc.ignore_linked_doctypes = existing + ("Counter Reading",)