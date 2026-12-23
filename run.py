import os
import sys

from dotenv import load_dotenv

from app import create_app
from app.db import DB_FILE

load_dotenv()

missing = [name for name in ("SECRET_KEY", "ADMIN_PIN") if not os.environ.get(name)]
if missing:
    sys.exit(f"Missing settings: {', '.join(missing)}. Add them to a .env file, see .env.example.")

if not DB_FILE.exists():
    sys.exit("No database found. Create one with setup_db.py first.")

create_app().run(host="127.0.0.1", port=int(os.environ.get("PORT", 5050)))
