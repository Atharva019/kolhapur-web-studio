"""Lead scoring per phase-1 table. Max score 100."""


def score_lead(lead: dict) -> int | None:
    """Return score 0-100, or None if the lead should be skipped (has a website)."""
    if lead.get("has_website"):
        return None  # gate: we only sell to businesses without websites
    score = 40  # no website
    if lead.get("phone"):
        score += 15
    if 10 <= int(lead.get("review_count") or 0) <= 200:
        score += 15
    if float(lead.get("rating") or 0) >= 4.0:
        score += 10
    if (lead.get("category") or "").strip().lower() in ("resort", "lodging"):
        score += 10
    if lead.get("ig_handle"):
        score += 5
    if "photo" in (lead.get("notes") or "").lower():
        score += 5
    return score
