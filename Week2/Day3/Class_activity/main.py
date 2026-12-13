from fastapi import FastAPI
from models import Invoice, Address
import service

app = FastAPI(title="Invoice Management API")


@app.get("/invoices/{invoice_id}/address",
         response_model=Address)
def get_address_by_invoice_id(invoice_id: str):

    return service.get_address_by_invoice_id(invoice_id)


@app.post("/invoices",
          response_model=Invoice,
          status_code=201)
def create_invoice(invoice: Invoice):

    return service.create_invoice(invoice)