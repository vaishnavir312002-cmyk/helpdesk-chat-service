import os
from dotenv import load_dotenv
from pathlib import Path

# ------------------------------------------------------
# LOAD .env FROM PROJECT ROOT (HelpDesk-Agent-main/.env)
# ------------------------------------------------------
ROOT = Path(__file__).resolve().parents[3]     # Go up 3 levels
ENV_FILE = ROOT / ".env"

print("🔍 Loading .env from:", ENV_FILE)

load_dotenv(ENV_FILE)

# ----------------------------
# GOOGLE GEMINI
# ----------------------------
gemini_api_key = os.getenv("GEMINI_API_KEY")
gemini_model = os.getenv("GEMINI_MODEL_NAME", "gemini-2.0-flash")

# ----------------------------
# SERVICE URLS
# ----------------------------
url_chat_service = os.getenv("CHAT_SERVICE")
url_mongodb_service = os.getenv("MONGODB_SERVICE")

# ----------------------------
# MONGODB
# ----------------------------
mongodb_host = os.getenv("MONGODB_HOST_TEST", "127.0.0.1")
mongodb_port = os.getenv("MONGODB_PORT_TEST", "27017")
mongodb_database = os.getenv("MONGODB_DATABASE_NAME_TEST", "helpdesk_db")

mongodb_uri = f"mongodb://{mongodb_host}:{mongodb_port}"

print("🔑 Gemini Key =", gemini_api_key)
print("💾 Mongo URI =", mongodb_uri)
print("💾 Mongo DB =", mongodb_database)
print("🌐 MONGODB_SERVICE =", url_mongodb_service)
print("🌐 CHAT_SERVICE =", url_chat_service)
