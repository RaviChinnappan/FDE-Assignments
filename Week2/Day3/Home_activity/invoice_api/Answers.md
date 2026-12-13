# Day 3 Homework – Answers

### 1. Why does main.py not call open() directly?

The main.py file is responsible for handling API requests and responses. File reading and writing are handled by repository.py to maintain separation of responsibilities.

### 2. If the JSON file became a PostgreSQL database, which file would change? Which files would not?

The repository.py file would change to connect to PostgreSQL instead of reading and writing JSON. The models.py, service.py and main.py files can remain unchanged if the repository interface stays the same.

### 3. Where did the missing-vendor rule go, in models.py or service.py? Why?

The missing-vendor rule belongs in service.py because it is a business rule. The models.py file allows the vendor to be optional, while service.py determines whether the invoice is INVALID.