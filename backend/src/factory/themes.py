"""Theme picker: category + name-hash so two same-category clients differ (flaw F16).

Theme ids must match sites/themes.ts.
"""

import hashlib

THEME_POOLS: dict[str, list[str]] = {
    "cafe": ["cafe-warm", "vibrant", "modern-minimal"],
    "restaurant": ["restaurant-classic", "vibrant", "modern-minimal"],
    "resort": ["resort-luxe", "modern-minimal", "cafe-warm"],
}
DEFAULT_POOL = ["modern-minimal", "vibrant", "cafe-warm"]


def pick_theme(category: str | None, business_name: str) -> str:
    pool = THEME_POOLS.get((category or "").strip().lower(), DEFAULT_POOL)
    # md5, not hash(): stable across processes so previews are reproducible
    digest = hashlib.md5(business_name.strip().lower().encode()).digest()
    return pool[digest[0] % len(pool)]
