import unittest
from main import route


class RoutesTest(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(route("/")[1]["service"], "__APP_NAME__")
        self.assertEqual(route("/health"), (200, {"status": "ok"}))
        self.assertEqual(route("/missing")[0], 404)
