from datetime import date

import pytest

from intake.extract import ExtractionError, extract_order
from intake.llm import RecordedLLM
from intake.models import OrderLine
from intake.sources import read_message
from tests.conftest import ROOT


def test_extracts_all_fields_from_a_recorded_answer():
    path = ROOT / "samples" / "order-1.eml"
    order = extract_order(read_message(path), RecordedLLM.for_sample(path))

    assert order.supplier == "Outdoor Supply BV"
    assert order.order_number == "PO-20417"
    assert order.delivery_date == date(2026, 12, 14)
    assert order.lines == (OrderLine("TENT-2P", 10, 189.00), OrderLine("STOVE-G", 24, 39.95))
    assert order.total == 2848.80


def test_the_prompt_contains_the_message_and_forbids_guessing():
    llm = RecordedLLM('{"supplier": "x", "order_number": "PO-00001", "delivery_date": "2026-12-14", "lines": []}')
    extract_order("Please deliver 3 tents", llm)

    assert "Please deliver 3 tents" in llm.prompts[0]
    assert "Do not guess" in llm.prompts[0]


@pytest.mark.parametrize(
    "answer",
    [
        "Sure! Here is the order: {...}",  # chatty answer instead of JSON
        '{"supplier": "x"}',  # fields missing
        '{"supplier": "x", "order_number": "PO-1", "delivery_date": null, "lines": []}',  # no date
    ],
)
def test_an_unusable_answer_raises_extraction_error(answer):
    with pytest.raises(ExtractionError):
        extract_order("any message", RecordedLLM(answer))


def test_a_missing_order_number_becomes_empty_so_validation_can_flag_it():
    llm = RecordedLLM('{"supplier": "x", "order_number": null, "delivery_date": "2026-12-14", "lines": []}')
    assert extract_order("msg", llm).order_number == ""
