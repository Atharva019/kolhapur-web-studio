"""CSV lead import. Idempotent on (name, phone) via upsert."""

import csv
import os
import sys

from src.db.client import get_supabase
from src.hunter.scoring import score_lead

REQUIRED_COLUMNS = {"name", "category", "phone"}


def _truthy(v: str) -> bool:
    return (v or "").strip().lower() in ("1", "true", "yes", "y")


def rows_to_leads(rows: list[dict], city: str, language: str,
                  suppressed: set[str] | None = None) -> tuple[list[dict], list[str]]:
    """Validate + score CSV rows. Returns (leads to insert, skip reasons).

    suppressed: phones (and names, for phoneless leads) of OPTED_OUT leads —
    re-importing must never resurrect them.
    """
    suppressed = suppressed or set()
    leads, skipped = [], []
    for i, row in enumerate(rows, start=2):  # start=2: header is line 1
        row = {k.strip(): (v or "").strip() for k, v in row.items()}
        if not row.get("name"):
            skipped.append(f"line {i}: missing name")
            continue
        if row.get("phone") in suppressed or row["name"] in suppressed:
            skipped.append(f"line {i}: {row['name']} opted out — suppressed")
            continue
        lead = {
            "name": row["name"],
            # "Cafe/Bakery" → "Cafe": templates + scoring key off the primary category
            "category": (row.get("category") or "").split("/")[0].strip() or None,
            "phone": row.get("phone") or None,
            "address": row.get("address") or None,
            "region": row.get("area") or None,
            "has_website": _truthy(row.get("has_website", "")),
            "instagram": row.get("ig_handle") or None,
            "source": "manual_csv",
            "status": "COLD",
            "city": city,
            "language": language,
        }
        score = score_lead(
            {**lead, "review_count": row.get("review_count") or row.get("reviews_count"),
             "rating": row.get("rating"),
             "notes": row.get("notes"), "ig_handle": lead["instagram"]}
        )
        if score is None:
            skipped.append(f"line {i}: {row['name']} already has a website")
            continue
        lead["score"] = score
        leads.append(lead)
    return leads, skipped


def import_csv(path: str) -> None:
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED_COLUMNS - set(c.strip() for c in reader.fieldnames or [])
        if missing:
            sys.exit(f"leads.csv missing columns: {sorted(missing)}")
        rows = list(reader)

    opted = get_supabase().table("leads").select("name,phone").eq("status", "OPTED_OUT").execute().data
    suppressed = {o["phone"] or o["name"] for o in opted}
    leads, skipped = rows_to_leads(
        rows, city=os.getenv("DEFAULT_CITY", "Kolhapur"), language=os.getenv("DEFAULT_LANGUAGE", "mr"),
        suppressed=suppressed,
    )
    for reason in skipped:
        print(f"  skip: {reason}")
    if leads:
        get_supabase().table("leads").upsert(leads, on_conflict="name,phone").execute()
    print(f"imported/updated {len(leads)} leads, skipped {len(skipped)}")
