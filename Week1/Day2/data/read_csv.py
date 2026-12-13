import csv
from pathlib import Path


def read_csv(file_path):
    csv_path = Path(file_path)

    if not csv_path.is_absolute():
        csv_path = Path(__file__).resolve().parent / csv_path

    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)

        for record in reader:
            print(record)


read_csv("invoices.csv")
    