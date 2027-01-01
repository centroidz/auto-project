from contextlib import ExitStack
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from config import Settings
from main import TITLE, create_app

BASE = "/api/v1/products"
SAMPLE = dict(name="Pen", description="Blue", price=1.25, quantity=4)


class ApiTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.settings = Settings(database=Path(directory.name) / "test.sqlite",
                                 origins=("http://localhost:5173",), body_limit=512)
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.client = self.stack.enter_context(TestClient(create_app(self.settings)))

    def test_health_and_methods(self):
        self.assertEqual(self.client.get("/").json(), {"service": TITLE, "docs": "/docs"})
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        self.assertIn("head", self.client.get("/openapi.json").json()["paths"][BASE])
        self.assertEqual(self.client.get("/missing").status_code, 404)
        self.assertEqual(self.client.post("/").status_code, 405)
        self.assertEqual(self.client.delete(BASE).status_code, 405)
        self.assertEqual(self.client.post(BASE + "/1").status_code, 405)
        head = self.client.head(BASE)
        self.assertEqual((head.status_code, head.content), (200, b""))
        options = self.client.options(BASE, headers={"Origin": "http://localhost:5173"})
        self.assertEqual((options.status_code, options.content), (204, b""))
        self.assertIn("POST", options.headers["allow"])
        self.assertEqual(options.headers["access-control-allow-origin"], "http://localhost:5173")

    def test_crud(self):
        created = self.client.post(BASE, json=SAMPLE)
        self.assertEqual(created.status_code, 201)
        path = created.headers["location"]
        self.assertEqual(path, BASE + "/1")
        original = created.json()["data"]
        self.assertTrue(original["created_at"] and original["updated_at"])
        self.assertEqual(self.client.get(path).json()["data"], original)
        self.assertEqual(self.client.get(BASE).json()["data"], [original])
        self.assertEqual(self.client.put(path, json={"name": "Book"}).status_code, 422)
        replacement = dict(name="Book", description="", price=19.99, quantity=8)
        updated = self.client.put(path, json=replacement)
        self.assertEqual(updated.status_code, 200)
        data = updated.json()["data"]
        self.assertEqual(data, {**original, **replacement, "updated_at": data["updated_at"]})
        patched = self.client.patch(path, json={"quantity": 0})
        self.assertEqual(patched.status_code, 200)
        item = patched.json()["data"]
        self.assertEqual(item, {**data, "quantity": 0, "updated_at": item["updated_at"]})
        deleted = self.client.delete(path)
        self.assertEqual((deleted.status_code, deleted.content), (204, b""))
        for method in ("GET", "PUT", "PATCH", "DELETE"):
            body = SAMPLE if method in ("PUT", "PATCH") else None
            error = self.client.request(method, path, json=body)
            self.assertEqual(error.status_code, 404)
            self.assertFalse(error.json()["success"])

    def test_validation_and_conflicts(self):
        for change in (dict(name=" "), dict(price=-1), dict(price=1.234), dict(quantity=1.5), dict(id=2)):
            response = self.client.post(BASE, json={**SAMPLE, **change})
            self.assertEqual(response.status_code, 422)
            self.assertTrue(response.json()["errors"])
        headers = {"Content-Type": "application/json"}
        self.assertEqual(self.client.post(BASE, content="{", headers=headers).status_code, 400)
        self.assertEqual(self.client.post(BASE, content="x" * 513, headers=headers).status_code, 413)
        self.assertEqual(self.client.post(BASE, json=SAMPLE).status_code, 201)
        self.assertEqual(self.client.post(BASE, json={**SAMPLE, "name": "PEN"}).status_code, 409)
        for patch in ({}, {"price": None}, {"created_at": "today"}):
            self.assertEqual(self.client.patch(BASE + "/1", json=patch).status_code, 422)
        for suffix in ("/abc", "?limit=101", "?sort=1%20DESC", "?min_price=5&max_price=2"):
            self.assertEqual(self.client.get(BASE + suffix).status_code, 422)

    def test_persistent_filtered_pages(self):
        for name, price, quantity in (("Pen", 1, 1), ("Book", 4, 1), ("Bag", 5, 0), ("Cup", 3, 1)):
            fields = dict(SAMPLE, name=name, price=price, quantity=quantity)
            self.client.post(BASE, json=fields)
        self.stack.close()
        with TestClient(create_app(self.settings)) as reopened:
            result = reopened.get(BASE, params=dict(search="BLUE", min_price=2, max_price=5, in_stock="true",
                                                    sort="price", order="desc", page=2, limit=1)).json()
            self.assertEqual(result["pagination"], dict(page=2, limit=1, total=2, pages=2))
            self.assertEqual(result["data"][0]["name"], "Cup")
            self.assertEqual(reopened.get(BASE + "?search=%25").json()["data"], [])
