from fastapi import FastAPI, HTTPException
from models import Expense
from repository import (
    load_expenses,
    create_expense as db_create_expense,
    delete_expense as db_delete_expense
)
from service import with_approval, summarize

app = FastAPI(title="Expense Management API")


# GET - Retrieve all expenses
@app.get("/expenses")
def get_all_expenses(approval: str = None):

    expenses = load_expenses()

    results = [with_approval(expense) for expense in expenses]

    if approval:
        results = [
            expense for expense in results
            if expense["approval"] == approval
        ]

    return results


# GET - Expense summary
@app.get("/expenses/summary")
def get_summary():

    expenses = load_expenses()

    return summarize(expenses)


# GET - Retrieve a single expense
@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):

    expenses = load_expenses()

    for expense in expenses:
        if expense["id"] == expense_id:
            return with_approval(expense)

    raise HTTPException(
        status_code=404,
        detail="Expense not found"
    )


# POST - Create a new expense
@app.post("/expenses")
def create_expense(expense: Expense):

    expenses = load_expenses()

    for existing_expense in expenses:
        if existing_expense["id"] == expense.id:
            raise HTTPException(
                status_code=400,
                detail="Expense ID already exists"
            )

    new_expense = expense.model_dump()

    new_expense = with_approval(new_expense)

    db_create_expense(new_expense)

    return new_expense


# DELETE - Remove an expense
@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):

    deleted = db_delete_expense(expense_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return {"message": "Expense deleted successfully"}