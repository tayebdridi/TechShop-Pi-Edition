import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]

load_dotenv(PROJECT_ROOT / ".env")

PI_API_BASE_URL = os.getenv(
    "PI_API_BASE_URL",
    "https://api.minepi.com/v2",
).rstrip("/")

PI_API_KEY = os.getenv("PI_API_KEY")

if not PI_API_KEY:
    raise RuntimeError("PI_API_KEY is missing from environment configuration.")