"""SQLite connections and versioned schema updates for the web application."""
import csv
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@contextmanager
def connection(path):
    db = sqlite3.connect(path, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def migrate(path):
    """Apply each migration once; import the original menu only on first setup."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with connection(path) as db:
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version > 1:
            raise RuntimeError("Versi database lebih baru dari aplikasi ini.")
        if version == 0:
            sql = (ROOT / "migrations" / "001_initial.sql").read_text(encoding="utf-8")
            for statement in sql.split(";"):
                if statement.strip():
                    db.execute(statement)
            with (ROOT / "data" / "menu.txt").open(encoding="utf-8-sig", newline="") as source:
                for row in csv.reader(source):
                    if not row:
                        continue
                    if len(row) != 4:
                        raise ValueError("Format menu awal harus berisi empat kolom.")
                    category, name, price, stock = (value.strip() for value in row)
                    db.execute(
                        "INSERT INTO menu(category, name, price, stock) VALUES (?, ?, ?, ?)",
                        (category, name, int(price), int(stock)),
                    )
            db.execute("PRAGMA user_version = 1")
