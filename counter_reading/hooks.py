app_name = "counter_reading"
app_title = "Printer Meter Manager"
app_publisher = "Mohanraj T S"
app_description = "Printer rental contracts and meter reading management"
app_email = "mohanrajts400@gmail.com"
app_license = "gpl-3.0"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "counter_reading",
# 		"logo": "/assets/counter_reading/logo.png",
# 		"title": "Printer Meter Manager",
# 		"route": "/counter_reading",
# 		"has_permission": "counter_reading.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `counter_reading/dock/counter_reading/counter_reading.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.

doctype_js = {"Sales Invoice": "public/js/sales_invoice.js"}

doc_events = {
	"Sales Invoice": {
		"on_cancel": "counter_reading.events.ignore_reading_link",
		"on_submit": "counter_reading.printer_meter_manager.doctype.counter_reading.counter_reading.link_amended_invoice",
	}
}
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/counter_reading/css/counter_reading.css"
# app_include_js = "/assets/counter_reading/js/counter_reading.js"

# include js, css files in header of web template
# web_include_css = "/assets/counter_reading/css/counter_reading.css"
# web_include_js = "/assets/counter_reading/js/counter_reading.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "counter_reading/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "counter_reading/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "counter_reading.utils.jinja_methods",
# 	"filters": "counter_reading.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "counter_reading.install.before_install"
after_install = "counter_reading.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "counter_reading.uninstall.before_uninstall"
# after_uninstall = "counter_reading.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "counter_reading.utils.before_app_install"
# after_app_install = "counter_reading.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "counter_reading.utils.before_app_uninstall"
# after_app_uninstall = "counter_reading.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "counter_reading.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "counter_reading.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "counter_reading.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["counter_reading.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"counter_reading.tasks.all"
# 	],
# 	"daily": [
# 		"counter_reading.tasks.daily"
# 	],
# 	"hourly": [
# 		"counter_reading.tasks.hourly"
# 	],
# 	"weekly": [
# 		"counter_reading.tasks.weekly"
# 	],
# 	"monthly": [
# 		"counter_reading.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "counter_reading.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "counter_reading.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "counter_reading.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "counter_reading.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["counter_reading.utils.before_request"]
# after_request = ["counter_reading.utils.after_request"]

# Job Events
# ----------
# before_job = ["counter_reading.utils.before_job"]
# after_job = ["counter_reading.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"counter_reading.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

