import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    database: Path = Path(os.getenv("DATABASE_PATH", "data/products.sqlite"))
    origins: tuple[str, ...] = tuple(
        s.strip() for s in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if s.strip()
    )
    body_limit: int = int(os.getenv("BODY_LIMIT_BYTES", "65536"))

    def __post_init__(self):
        if self.body_limit < 1:
            raise ValueError("BODY_LIMIT_BYTES must be positive")
