import json
from pathlib import Path
from fastapi import HTTPException
from models import Invoice, Address



json_file_path = Path(__file__).parent / "invoices.json"


# Read all invoices
def read_invoices():
    with open(json_file_path, "r") as jsonfile:
        data = json.load(jsonfile)

    return data


# Save invoices
def save_invoices(data):
    with open(json_file_path, "w") as jsonfile:
        json.dump(data, jsonfile, indent=4)


# Fetch address based on invoice ID
def get_address_by_invoice_id(invoice_id: str):

    if not invoice_id.strip():
        raise HTTPException(
            status_code=422,
            detail="Invoice ID cannot be empty"
        )

    invoices = read_invoices()

    for invoice in invoices:
        if invoice["invoice_id"] == invoice_id:
            return Address(**invoice["address"])

    raise HTTPException(
        status_code=404,
        detail="Invoice not found"
    )


# Create a new invoice
def create_invoice(invoice: Invoice):

    invoices = read_invoices()

    if not invoice.invoice_id.strip():
        raise HTTPException(
            status_code=422,
            detail="Invoice ID cannot be empty"
        )

    for existing_invoice in invoices:
        if existing_invoice["invoice_id"] == invoice.invoice_id:
            raise HTTPException(
                status_code=409,
                detail="Invoice ID already exists"
            )

    new_invoice = invoice.model_dump()

    invoices.append(new_invoice)

    save_invoices(invoices)

    return new_invoice