import json

json_file_path = 'data/invoices.json'

with open(json_file_path, 'r') as jsonfile:
    data = json.load(jsonfile)

for row in data:
    if "amount" in row and row["amount"]:
        row["amount"] = int(row["amount"])

with open(json_file_path, 'w') as jsonfile:
    json.dump(data, jsonfile, indent=4)
    
    #keyerror occurs if "amount" key is missing in any row

print("JSON updated successfully")