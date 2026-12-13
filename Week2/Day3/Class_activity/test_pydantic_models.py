import pytest
from pydantic import ValidationError

from Week2.Day3.Class_activity.pydantic_models import AmazonProductListing


def valid_product():
    return {
        "product_id": 123,
        "amount": 999,
        "quantity": 10,
        "description": "Wireless Keyboard",
    }


def test_accepts_valid_product_with_review_count():
    product = AmazonProductListing(**valid_product(), review_count=4)

    assert product.product_id == 123
    assert product.review_count == 4


def test_review_count_is_optional():
    product = AmazonProductListing(**valid_product())

    assert product.review_count is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("product_id", -1),
        ("product_id", 0),
        ("amount", -1),
        ("amount", 0),
        ("quantity", -1),
        ("quantity", 0),
        ("review_count", -1),
        ("review_count", 0),
        ("review_count", 6),
    ],
)
def test_rejects_invalid_numeric_values(field, value):
    data = valid_product()
    data[field] = value

    with pytest.raises(ValidationError):
        AmazonProductListing(**data)
