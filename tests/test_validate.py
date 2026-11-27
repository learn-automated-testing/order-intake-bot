from datetime import date

from intake.models import Order, OrderLine
from intake.validate import validate


def make_order(**changes):
    fields = dict(
        supplier="Outdoor Supply BV",
        order_number="PO-20417",
        delivery_date=date(2026, 12, 14),
        lines=(OrderLine("TENT-2P", 10, 189.00),),
    )
    fields.update(changes)
    return Order(**fields)


def test_a_correct_order_has_no_issues(catalog, today):
    assert validate(make_order(), catalog, today) == []


def test_order_number_must_look_like_po_and_five_digits(catalog, today):
    issues = validate(make_order(order_number="20417"), catalog, today)
    assert issues == ["Order number '20417' does not match PO-12345"]


def test_delivery_today_is_fine_but_yesterday_is_not(catalog, today):
    assert validate(make_order(delivery_date=today), catalog, today) == []
    assert validate(make_order(delivery_date=date(2026, 11, 30)), catalog, today) == [
        "Delivery date 2026-11-30 is in the past"
    ]


def test_price_within_five_percent_of_catalog_is_accepted(catalog, today):
    lines = (OrderLine("TENT-2P", 10, 189.00 * 1.049),)
    assert validate(make_order(lines=lines), catalog, today) == []


def test_price_more_than_five_percent_off_needs_review(catalog, today):
    lines = (OrderLine("BAG-30L", 40, 71.00),)
    assert validate(make_order(lines=lines), catalog, today) == [
        "BAG-30L: price 71.00 differs 10% from catalog 64.50"
    ]


def test_unknown_sku_and_zero_quantity_are_reported(catalog, today):
    lines = (OrderLine("TENT-9P", 1, 500.00), OrderLine("STOVE-G", 0, 39.95))
    assert validate(make_order(lines=lines), catalog, today) == [
        "Unknown SKU TENT-9P",
        "STOVE-G: quantity must be at least 1, got 0",
    ]


def test_an_order_without_lines_is_reported(catalog, today):
    assert validate(make_order(lines=()), catalog, today) == ["Order has no lines"]
