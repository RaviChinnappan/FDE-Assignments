import csv
from pathlib import Path


def sum_matching_amounts(file_path):
    csv_path = Path(file_path)

    if not csv_path.is_absolute():
        csv_path = Path(__file__).resolve().parent / csv_path

    total = 0

    try:
        with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)

            for record in reader:
                try:
                    vendor = record["vendor_name"]
                    amount = int(record["amount"])

                    if amount > 50000 and "s" in vendor.lower():
                        total += amount
                except (KeyError, TypeError, ValueError):
                    continue
    except (FileNotFoundError, OSError):
        print("Could not read the CSV file.")

    return total


if __name__ == "__main__":
    sum_value = sum_matching_amounts("invoices.csv")
    print("Sum:", sum_value)