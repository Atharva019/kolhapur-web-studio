from src.hunter.importer import rows_to_leads
from src.hunter.scoring import score_lead


def test_website_gate_skips():
    assert score_lead({"has_website": True, "phone": "9"}) is None


def test_base_score_no_website_only():
    assert score_lead({}) == 40


def test_max_score():
    lead = {
        "phone": "9876543210",
        "review_count": "150",
        "rating": "4.5",
        "category": "Resort",
        "ig_handle": "@x",
        "notes": "great photos on maps",
    }
    assert score_lead(lead) == 100


def test_review_count_bounds():
    assert score_lead({"review_count": "9"}) == 40
    assert score_lead({"review_count": "10"}) == 55
    assert score_lead({"review_count": "200"}) == 55
    assert score_lead({"review_count": "201"}) == 40


def test_rating_threshold():
    assert score_lead({"rating": "3.9"}) == 40
    assert score_lead({"rating": "4.0"}) == 50


def test_rows_to_leads_validates_and_skips():
    rows = [
        {"name": "Cafe A", "category": "cafe", "phone": "1", "has_website": ""},
        {"name": "", "category": "cafe", "phone": "2"},          # no name
        {"name": "Has Site", "category": "cafe", "phone": "3", "has_website": "yes"},
    ]
    leads, skipped = rows_to_leads(rows, city="Kolhapur", language="mr")
    assert [l["name"] for l in leads] == ["Cafe A"]
    assert leads[0]["status"] == "COLD" and leads[0]["score"] == 55
    assert len(skipped) == 2
