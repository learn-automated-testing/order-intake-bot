from intake.llm import RecordedLLM
from intake.pipeline import process
from intake.sources import read_message
from tests.conftest import ROOT, InMemoryErp


def run(sample, erp, catalog, today):
    path = ROOT / "samples" / sample
    return process(read_message(path), RecordedLLM.for_sample(path), erp, catalog, today)


def test_a_clean_order_is_booked(erp, catalog, today):
    result = run("order-1.eml", erp, catalog, today)

    assert result.status == "booked"
    assert result.erp_id == "ERP-1001"
    assert [order.order_number for order in erp.booked] == ["PO-20417"]


def test_a_price_change_goes_to_a_human_and_is_not_booked(erp, catalog, today):
    result = run("order-2.eml", erp, catalog, today)

    assert result.status == "needs_review"
    assert result.issues == ["BAG-30L: price 71.00 differs 10% from catalog 64.50"]
    assert erp.booked == []


def test_a_vague_message_fails_safely(erp, catalog, today):
    result = run("order-3.eml", erp, catalog, today)

    assert result.status == "failed"
    assert erp.booked == []


def test_an_erp_outage_is_reported_not_swallowed(catalog, today):
    result = run("order-1.eml", InMemoryErp(refuse=True), catalog, today)

    assert result.status == "failed"
    assert "503" in result.issues[0]
