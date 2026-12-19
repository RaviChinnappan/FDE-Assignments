from database import get_connection
from psycopg.rows import dict_row


# Read all expenses from PostgreSQL
def load_expenses():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("SELECT * FROM expenses ORDER BY id")
            expenses = cursor.fetchall()

            for expense in expenses:
                expense["amount"] = float(expense["amount"])

            return expenses


# Insert a new expense into PostgreSQL
def create_expense(expense):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO expenses
                (id, employee, category, amount, status, approval)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    expense["id"],
                    expense["employee"],
                    expense["category"],
                    expense["amount"],
                    expense["status"],
                    expense["approval"]
                )
            )


# Delete an expense from PostgreSQL
def delete_expense(expense_id):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "DELETE FROM expenses WHERE id = %s",
                (expense_id,)
            )
            return cursor.rowcount > 0