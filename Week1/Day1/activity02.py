invoices = [
    {"id": "INV-101", "vendor": "ABC Ltd", "amount": 85000},
    {"id": "INV-102", "vendor": "XYZ Corp", "amount": 142500},
    {"id": "INV-103", "vendor": "ABC Ltd", "amount": 550000},
    {"id": "INV-104", "vendor": "Delta Ltd", "amount": 25000},
    {"id": "INV-105", "vendor": "XYZ Corp", "amount": 47500},
    {"id": "INV-106", "vendor": "ABC Ltd", "amount": 120000}
]

escalated = []

for inv in invoices:
    amount = inv["amount"]

    if amount > 500000:
        approver = "Finance Controller"
    elif amount > 100000:
        approver = "Manager"
    else:
        approver = "Standard Process"

    inv["approver"] = approver

    print(inv["id"], "->", approver)

    if approver != "Standard Process":
        escalated.append(inv["id"])

print("Escalated invoices:", escalated)
print("Total escalated invoices:", len(escalated))