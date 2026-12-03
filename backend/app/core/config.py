"""Read settings once; never ship a signing key in source code."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

from ecommerce_analytics.config import DbConfig


@dataclass
class Settings:
    url: str
    key: str
    origins: list[str]
    secure: bool = False

    @classmethod
    def read(cls):
        load_dotenv()
        key = os.getenv("JWT_SECRET", "")
        if len(key) < 32:
            raise ValueError("JWT_SECRET must contain at least 32 characters.")
        url = os.getenv("DATABASE_URL")
        if not url:
            url = DbConfig.from_env().db_url().render_as_string(hide_password=False)
        secure = os.getenv("COOKIE_SECURE", "false").lower() == "true"
        origins = os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://localhost:8080"
        ).split(",")
        return cls(url, key, [x.strip() for x in origins], secure)
