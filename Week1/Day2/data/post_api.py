
import csv
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

CSV_FILE = Path(__file__).resolve().with_name("invoices.csv")


# Define invoice structure
class Invoice(BaseModel):
    invoice_id: str
    vendor_name: str
    amount: float
    status: str


# Read invoices from CSV
def read_from_csv(file_path):
    with file_path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


# GET all invoices or a specific invoice
@app.get("/invoices")
@app.get("/invoices/{invoice_id}")
def get_invoices(invoice_id: str | None = None):
    invoices = read_from_csv(CSV_FILE)

    if invoice_id is None:
        return invoices

    for invoice in invoices:
        if invoice["invoice_id"] == invoice_id:
            return invoice

    raise HTTPException(status_code=404, detail="Invoice not found")


# POST - Create a new invoice
@app.post("/invoices")
def create_invoice(invoice: Invoice):
    new_invoice = invoice.model_dump()

    with CSV_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=new_invoice.keys())
        writer.writerow(new_invoice)

    return read_from_csv(CSV_FILE)
