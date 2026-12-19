import csv
import json
from pathlib import Path

DATA_FOLDER = Path(__file__).parent / "data"

CSV_FILE = DATA_FOLDER / "expenses.csv"
JSON_FILE = DATA_FOLDER / "expenses.json"

expenses = []
loaded_ids = set()
skipped_ids = []

with open(CSV_FILE, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:

        try:
            expense_id = int(row["id"])
            amount = float(row["amount"])

        except ValueError:
            skipped_ids.append(row["id"])
            continue

        if amount <= 0:
            skipped_ids.append(str(expense_id))
            continue

        if expense_id in loaded_ids:
            skipped_ids.append(str(expense_id))
            continue

        expense = {
            "id": expense_id,
            "employee": row["employee"].strip() or None,
            "category": row["category"],
            "amount": amount,
            "status": "PENDING"
        }

        expenses.append(expense)
        loaded_ids.add(expense_id)

with open(JSON_FILE, "w", encoding="utf-8") as file:
    json.dump(expenses, file, indent=2)

print(
    f"Loaded {len(expenses)}, "
    f"skipped {len(skipped_ids)} "
    f"(ids {', '.join(skipped_ids)})"
)