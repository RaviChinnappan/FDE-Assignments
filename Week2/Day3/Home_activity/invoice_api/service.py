def determine_approval(invoice):
    if not invoice["vendor"]:
        return "INVALID"
    elif invoice["amount"] > 100000:
        return "FINANCE_REVIEW"
    elif invoice["amount"] >= 25000:
        return "MANAGER_REVIEW"
    else:
        return "STANDARD"


def find_invoice(invoices, invoice_id):
    for invoice in invoices:
        if invoice["id"] == invoice_id:
            return invoice

    return None