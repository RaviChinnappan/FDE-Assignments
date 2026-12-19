
# Week 2 Assignment - 

## 1. Row 7 has no employee. Pydantic accepts it and the chef marks it INVALID. Why is that split between the form and the chef?

My understanding is that `models.py` is responsible for validating the data types and required fields. Since employee is an optional field, Pydantic accepts the record even if the employee name is missing.

However, as per our business requirement, an expense without an employee name is invalid. That decision is handled in `service.py` because it is part of our business logic.

---

## 2. If the company moved from PostgreSQL to another database next month, which files would change and which would stay the same?

Based on what we implemented:

**Files that would change:**

- `database.py` - Database connection.
- `repository.py` - Reading and writing data.
- Schema, seed scripts and database configuration, if required.

**Files that would stay the same:**

- `models.py`
- `service.py`
- `main.py`

These files can remain unchanged as long as the repository provides the same functions and data.

This helped me understand the advantage of separating database operations from business logic.

---

## 3. Why do we write WHERE id = %s with a tuple, instead of putting the id inside the SQL string with an f-string?

My understanding is that using `%s` allows us to pass the input value separately from the SQL query.

For example:

```python
cursor.execute(
    "DELETE FROM expenses WHERE id = %s",
    (expense_id,)
)
```

The database driver handles the value safely instead of treating it as part of the SQL command.

This helps prevent SQL injection and makes our database operations more secure.
