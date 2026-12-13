from fastapi import FastAPI, HTTPException
from models import Invoice
from service import determine_approval, find_invoice
from repository import load_invoices, save_invoices

app = FastAPI(title="Invoice Management API")


# 1. GET - All invoices
@app.get("/invoices")
def get_all_invoices():
    invoices = load_invoices()

    for invoice in invoices:
        invoice["approval"] = determine_approval(invoice)

    return invoices


# 2. GET - Specific invoice
@app.get("/invoices/{id}")
def get_invoice(id: int):
    invoices = load_invoices()
    invoice = find_invoice(invoices, id)

    if invoice is None:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    invoice["approval"] = determine_approval(invoice)

    return invoice


# 3. POST - Create new invoice
@app.post("/invoices")
def create_invoice(invoice: Invoice):
    invoices = load_invoices()

    if find_invoice(invoices, invoice.id) is not None:
        raise HTTPException(
            status_code=400,
            detail="Invoice ID already exists"
        )

    new_invoice = invoice.model_dump()

    invoices.append(new_invoice)
    save_invoices(invoices)

    return new_invoice


# 4. DELETE - Remove invoice
@app.delete("/invoices/{id}")
def delete_invoice(id: int):
    invoices = load_invoices()
    invoice = find_invoice(invoices, id)

    if invoice is None:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    invoices.remove(invoice)
    save_invoices(invoices)

    return {"message": "Invoice deleted successfully"}