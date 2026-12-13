import csv
import json

csv_file_path = 'data/invoices.csv'
json_file_path = 'data/invoices.json'

data = []

with open(csv_file_path, newline='') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        data.append(row)

# Skip the last row
data = data[:-1]

with open(json_file_path, 'w') as jsonfile:
    json.dump(data, jsonfile, indent=4)