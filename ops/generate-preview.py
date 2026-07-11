#!/usr/bin/env python3
"""Generate a watermarked preview site for a lead (zero LLM calls — bank copy).

Usage: python ops/generate-preview.py --lead-id <uuid> [--deploy]
Logic lives in backend/src/factory/preview.py (shared with the worker's
preview_requested handler); this is just the CLI.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from src.factory.preview import build_preview, deploy_preview  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lead-id", required=True)
    parser.add_argument("--deploy", action="store_true", help="also deploy to previews-{slug}.pages.dev (30-day expiry)")
    parser.add_argument("--premium", action="store_true", help="premium theme + animated premium block sequence")
    parser.add_argument("--theme", choices=["premium-heirloom", "premium-flame", "premium-patisserie", "premium-manuscript"],
                        help="which premium theme (default premium-heirloom); pick from the business's real identity")
    args = parser.parse_args()
    if args.theme and not args.premium:
        parser.error("--theme requires --premium")
    out = build_preview(args.lead_id, premium=args.premium, theme=args.theme)
    rel = out.relative_to(ROOT)
    print(f"\nPreview built: {rel}")
    if args.deploy:
        print(f"Preview live: {deploy_preview(args.lead_id, out)} (expires in 30 days)")
    else:
        print(f"Serve it: python -m http.server 8080 -d {rel}")
