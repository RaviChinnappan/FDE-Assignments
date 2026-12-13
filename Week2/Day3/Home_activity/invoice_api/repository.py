import json

FILE_PATH = "data/invoices.json"


def load_invoices():
    try:
        with open(FILE_PATH, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_invoices(invoices):
    with open(FILE_PATH, "w") as file:
        json.dump(invoices, file, indent=2)