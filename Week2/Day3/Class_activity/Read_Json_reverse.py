#read json file in reverse order
import json

json_file_path = 'data/invoices.json'

with open(json_file_path, 'r') as jsonfile:
    data = json.load(jsonfile)

data.reverse()

for row in data:
    print(row)