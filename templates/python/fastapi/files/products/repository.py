import sqlite3
from pathlib import Path

from database import connection
from responses import ApiError
from .models import Product, cents
from .schemas import Filters

SORT_COLUMNS = {
    "id": "id", "name": "name", "price": "price_cents", "quantity": "quantity",
    "created_at": "created_at", "updated_at": "updated_at",
}


def product(row: sqlite3.Row | None) -> Product | None:
    if row is None:
        return None
    fields = dict(row)
    return Product(price=fields.pop("price_cents") / 100, **fields)


class ProductRepository:
    def __init__(self, path: Path):
        self.path = path

    def find(self, id: int):
        with connection(self.path) as db:
            return product(db.execute("SELECT * FROM products WHERE id = ?", (id,)).fetchone())

    def _write(self, sql: str, fields: dict):
        if "price" in fields:
            fields["price_cents"] = cents(fields.pop("price"))
        try:
            with connection(self.path) as db:
                return product(db.execute(sql, fields).fetchone())
        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed: products.name" in str(exc):
                raise ApiError(409, "Product name already exists") from exc
            raise

    def insert(self, fields: dict):
        return self._write("""INSERT INTO products (name, description, price_cents, quantity)
            VALUES (:name, :description, :price_cents, :quantity) RETURNING *""", fields)

    def update(self, id: int, fields: dict):
        params = dict(id=id, name=None, description=None, price_cents=None, quantity=None)
        params.update(fields)
        return self._write("""UPDATE products SET name = coalesce(:name, name),
            description = coalesce(:description, description),
            price_cents = coalesce(:price_cents, price_cents),
            quantity = coalesce(:quantity, quantity),
            updated_at = strftime('%Y-%m-%dT%H:%M:%fZ','now')
            WHERE id = :id RETURNING *""", params)

    def remove(self, id: int):
        with connection(self.path) as db:
            return db.execute("DELETE FROM products WHERE id = ?", (id,)).rowcount

    def list(self, query: Filters):
        filters, values = [], []
        if query.search:
            filters.append("(instr(lower(name), lower(?)) OR instr(lower(description), lower(?)))")
            values.extend([query.search, query.search])
        if query.min_price is not None:
            filters.append("price_cents >= ?")
            values.append(cents(query.min_price))
        if query.max_price is not None:
            filters.append("price_cents <= ?")
            values.append(cents(query.max_price))
        if query.in_stock is not None:
            filters.append("quantity > 0" if query.in_stock == "true" else "quantity = 0")
        where = " WHERE " + " AND ".join(filters) if filters else ""
        ordering = SORT_COLUMNS[query.sort] + (" DESC" if query.order == "desc" else " ASC")
        with connection(self.path) as db:
            db.execute("BEGIN")
            total = db.execute("SELECT count(*) FROM products" + where, values).fetchone()[0]
            rows = db.execute(f"SELECT * FROM products{where} ORDER BY {ordering}, id LIMIT ? OFFSET ?",
                              [*values, query.limit, (query.page - 1) * query.limit])
            return [product(row) for row in rows], total
