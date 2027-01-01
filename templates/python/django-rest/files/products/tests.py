from rest_framework.test import APITestCase


class ProductsTest(APITestCase):
    def test_crud(self):
        base = "/api/v1/products"
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        fields = {"name": "Pencil", "price": "1.25", "quantity": 5}
        created = self.client.post(base, fields, format="json")
        self.assertEqual(created.status_code, 201)
        path = f"{base}/{created.data['id']}"
        self.assertEqual(self.client.get(base + "?search=pen").data["count"], 1)
        self.assertEqual(self.client.get(path).data["name"], "Pencil")
        self.assertEqual(self.client.put(path, dict(fields, quantity=0), format="json").status_code, 200)
        self.assertEqual(self.client.patch(path, {"quantity": -1}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(path, {"quantity": 3}, format="json").data["quantity"], 3)
        self.assertEqual(self.client.delete(path).status_code, 204)
        self.assertEqual(self.client.get(path).status_code, 404)
