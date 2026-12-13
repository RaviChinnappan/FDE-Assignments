
import csv
from pathlib import Path
from fastapi import FastAPI, HTTPException

app = FastAPI()

CSV_FILE = Path(__file__).resolve().with_name("invoices.csv")


# Read invoices from CSV
def read_from_csv(file_path):
    with file_path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


# DELETE a specific invoice
@app.delete("/invoices/{invoice_id}")
def delete_invoice(invoice_id: str):
    invoices = read_from_csv(CSV_FILE)

    for invoice in invoices:
        if invoice["invoice_id"] == invoice_id:
            invoices.remove(invoice)
            break
    else:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["invoice_id", "vendor_name", "amount", "status"]
        )
        writer.writeheader()
        writer.writerows(invoices)

    return read_from_csv(CSV_FILE)
