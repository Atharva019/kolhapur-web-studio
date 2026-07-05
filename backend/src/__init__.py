from pathlib import Path

from dotenv import load_dotenv

# repo-root .env, loaded once for anything importing src.*
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
