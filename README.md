# Printer Meter Manager

Manage printer and copier rental contracts, record meter readings, and bill excess copies, all inside ERPNext.

## What it does

Rental companies charge a fixed rent plus a charge for copies above a free allowance. This app tracks the contract, the meter readings, and the excess billing for each machine.

### Features

- **Printer Contract** linked to an ERPNext Asset and Customer
  - Rent amount, rent frequency and reading frequency (Monthly / Bi-Monthly / Quarterly)
  - Free copies and excess rates for B/W and Color
  - Opening meter readings for A4, A3 and A5
  - Machine delivery date and pullout date
- **Automatic Asset Movement** when a machine is installed at a customer site or pulled out
- **Counter Reading** for each reading cycle
  - Previous reading is fetched automatically (opening reading for the first one)
  - Consumption is calculated per paper size: A3 counts as 2 A4, A5 counts as 0.5 A4
  - Free copies are prorated by the number of days between readings
  - Excess copies and amount are shown before saving
  - Validation for lower-than-previous readings and minimum days between readings
- **Draft Sales Invoice** created on submit, with excess B/W and Color copies as line items
  - Cancel and amend flows keep the invoice linked to the reading
- **Reading schedule** with last reading date and next reading due date on each contract

## Requirements

- Frappe Framework v16
- ERPNext v16

## Installation

On Frappe Cloud, install the app from the Marketplace. For a self-hosted bench:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench --site your-site install-app counter_reading
```

Complete the ERPNext setup wizard before installing, so Item Groups and UOMs exist.

## How to use

1. Create a **Location** for each customer site, and a submitted **Asset** for each machine.
2. Create a **Printer Contract**: select the customer, asset, delivery date, rates, free copies and opening readings.
3. At each reading cycle, create a **Counter Reading**, select the contract, enter the current counters and submit.
4. Review the draft **Sales Invoice** created for excess copies.
5. To end a contract, submit a Closing reading, then move the machine to its return location.

## Good to know

- The invoice includes **excess copies only**. Rental charges are not added to it.
- Free copies are defined **per reading period**. Proration uses 30 days per month.
- Billing items "A4 B/W" and "A4 Color" are created automatically if they do not exist.

## Contributing

This app uses `pre-commit` for formatting and linting. Install [pre-commit](https://pre-commit.com/#installation) and enable it:

```bash
cd apps/counter_reading
pre-commit install
```

Tools used: ruff, eslint, prettier, pyupgrade.

## CI

GitHub Actions runs:

- **CI:** installs the app and runs unit tests on every push to `version-16`
- **Linters:** runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request

## Authors

Built by Mohanraj T S

## License

GPL-3.0. See `license.txt`.