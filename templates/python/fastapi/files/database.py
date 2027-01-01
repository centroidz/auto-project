import argparse
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from config import Settings


@contextmanager
def connection(path: Path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def migrate(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with connection(path) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS migrations (name TEXT PRIMARY KEY)")
        applied = {row["name"] for row in db.execute("SELECT name FROM migrations")}
        for file in sorted(Path(__file__).with_name("migrations").glob("*.sql")):
            if file.name in applied:
                continue
            # executescript would implicitly commit the current transaction.
            statement = ""
            for char in file.read_text(encoding="utf-8"):
                statement += char
                if char == ";" and sqlite3.complete_statement(statement):
                    db.execute(statement)
                    statement = ""
            if statement.strip():
                db.execute(statement)
            db.execute("INSERT INTO migrations (name) VALUES (?)", (file.name,))


def seed(path: Path):
    with connection(path) as db:
        db.execute("""INSERT INTO products (name, description, price_cents, quantity)
                      VALUES (?, ?, ?, ?) ON CONFLICT(name) DO NOTHING""",
                   ("Sample Product", "Seed example", 15000, 10))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["migrate", "seed"])
    args = parser.parse_args()
    target = Settings().database
    migrate(target)
    if args.action == "seed":
        seed(target)
    print("Database ready:", target)
