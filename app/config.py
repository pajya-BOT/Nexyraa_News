import os
from dotenv import load_dotenv

# Load .env file locally
load_dotenv()

# ---------- DATABASE ----------
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("❌ DATABASE_URL not found in environment variables")

# Optional debug (only local)
if os.getenv("ENV") == "dev":
    print("Loaded DB URL:", DATABASE_URL[:30])
