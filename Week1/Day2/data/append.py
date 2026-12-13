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


def append_csv(file_path, record):
    csv_path = Path(file_path)

    if not csv_path.is_absolute():
        csv_path = Path(__file__).resolve().parent / csv_path

    needs_newline = csv_path.stat().st_size > 0 and csv_path.read_bytes().endswith(b"\n") is False

    with csv_path.open("a", newline="", encoding="utf-8") as csv_file:
        if needs_newline:
            csv_file.write("\n")
        writer = csv.writer(csv_file)
        writer.writerow(record)


append_csv("invoices.csv", ["Inv-105", "Mac", "65000", "Pending"])
append_csv("invoices.csv", ["Inv-105", "Xbox", "85000", "paid"])

read_csv("invoices.csv")
    