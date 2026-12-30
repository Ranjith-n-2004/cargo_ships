from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from .models import Cargo


class CargoValidationTests(APITestCase):
    def test_create_validate_and_update(self):
        self.client.force_authenticate(User.objects.create_user("operator"))
        url = "/api/cargo/"
        payload = dict(cargoId="C1", cargoType="Steel", weightTonnes=1300, volumeM3=None,
                       maxAllowableDraftM=None, specialHandling="", restrictions="",
                       origin="A", destination="B", requiredDeliveryDate="2027-03-10")
        created = self.client.post(url, payload, format="json")
        self.assertEqual(created.status_code, 201)
        for field in ("cargoId", "volumeM3", "maxAllowableDraftM"):
            with self.subTest(field=field):
                data = payload if field == "cargoId" else {**payload, "cargoId": "C2", field: 0}
                response = self.client.post(url, data, format="json")
                self.assertEqual(response.status_code, 400)
                self.assertIn(field, response.data["errors"])
        self.assertEqual(Cargo.objects.count(), 1)
        payload.update(volumeM3=700, maxAllowableDraftM=10)
        updated = self.client.put(f"{url}{created.data['id']}/", payload, format="json")
        self.assertEqual(updated.status_code, 200)
