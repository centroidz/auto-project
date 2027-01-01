import unittest
from app import create_app


class RoutesTest(unittest.TestCase):
    def test_routes(self):
        client = create_app().test_client()
        self.assertEqual(client.get("/health").json, {"status": "ok"})
        self.assertEqual(client.get("/api/v1/hello/Ada").json, {"message": "Hello, Ada!"})
        self.assertEqual(client.get("/missing").status_code, 404)
