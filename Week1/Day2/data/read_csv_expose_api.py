
import csv
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

CSV_FILE = Path(__file__).resolve().with_name("invoices.csv")
FIELDNAMES = ["invoice_id", "vendor_name", "amount", "status"]


def read_from_csv(file_path):
    with file_path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


# GET all invoices
@app.get("/invoices")
def get_invoices():
    return read_from_csv(CSV_FILE)


# GET a specific invoice
@app.get("/invoices/{invoice_id}")
def get_invoice_by_id(invoice_id: str):
    invoices = read_from_csv(CSV_FILE)

    for invoice in invoices:
        if invoice["invoice_id"] == invoice_id:
            return invoice

    raise HTTPException(status_code=404, detail="Invoice not found")


class Invoice(BaseModel):
    invoice_id: str
    vendor_name: str
    amount: float
    status: str


def append_to_csv(file_path, invoice: Invoice):
    needs_newline = file_path.stat().st_size > 0 and not file_path.read_bytes().endswith(b"\n")
    with file_path.open("a", newline="", encoding="utf-8") as file:
        if needs_newline:
            file.write("\n")
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        row = invoice.model_dump()
        row["amount"] = int(row["amount"]) if float(row["amount"]).is_integer() else row["amount"]
        writer.writerow(row)


# POST a new invoice -> append to CSV and return all invoices
@app.post("/invoices", status_code=201)
def create_invoice(invoice: Invoice):
    invoices = read_from_csv(CSV_FILE)
    if any(inv["invoice_id"] == invoice.invoice_id for inv in invoices):
        raise HTTPException(status_code=409, detail="Invoice ID already exists")

    append_to_csv(CSV_FILE, invoice)
    return read_from_csv(CSV_FILE)
