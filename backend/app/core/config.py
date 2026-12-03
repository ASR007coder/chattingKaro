
import os

from dotenv import load_dotenv

# Load environment variables from the project root .env
load_dotenv()

APP_NAME = os.getenv("APP_NAME", "chattingKaro")

APP_ENV = os.getenv("APP_ENV", "development")

DEBUG = os.getenv("DEBUG", "False").lower() == "true"

DATABASE_URL = os.getenv(
    "DATABASE_URL",
)

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0"
)
SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing from environment variables")