import os
from pathlib import Path

from dotenv import load_dotenv


_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(dotenv_path=_PROJECT_ROOT / ".env")


class Settings:
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./app.db")
        self.jwt_secret = os.getenv("JWT_SECRET", os.getenv("JWT_TOKEN", "change-me"))
        self.jwt_algorithm = os.getenv("JWT_ALGORITHM", "HS256")
        self.jwt_expire_minutes = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))
        self.superuser_email = os.getenv("SUPERUSER_EMAIL", "admin@example.com")
        self.superuser_password = os.getenv("SUPERUSER_PASSWORD", "admin123")
        self.superuser_name = os.getenv("SUPERUSER_NAME", "Admin")


settings = Settings()
