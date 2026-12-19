def determine_approval(expense):
    amount = expense["amount"]
    category = expense["category"]

    if not expense["employee"]:
        return "INVALID"

    elif amount > 50000:
        return "FINANCE_REVIEW"

    elif amount >= 10000:
        return "MANAGER_REVIEW"

    elif category == "EQUIPMENT" and amount >= 5000:
        return "MANAGER_REVIEW"

    else:
        return "AUTO_APPROVE"


def with_approval(expense):
    result = expense.copy()
    result["approval"] = determine_approval(expense)
    return result


def summarize(expenses):
    total_amount = 0

    by_approval = {
        "AUTO_APPROVE": 0,
        "MANAGER_REVIEW": 0,
        "FINANCE_REVIEW": 0,
        "INVALID": 0
    }

    by_category = {}

    for expense in expenses:
        amount = float(expense["amount"])
        category = expense["category"]
        approval = determine_approval(expense)

        total_amount += amount
        by_approval[approval] += 1

        by_category[category] = (
            by_category.get(category, 0) + amount
        )

    return {
        "total_claims": len(expenses),
        "total_amount": round(total_amount, 2),
        "by_approval": by_approval,
        "by_category": {
            key: round(value, 2)
            for key, value in by_category.items()
        }
    }