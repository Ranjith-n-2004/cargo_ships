from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from cargo.models import Cargo
from vessels.models import Vessel

class VoyageFeasibilityAPITests(TestCase):
    def setUp(self):
        user = User.objects.create_user(username='voyage-operator', password='isolated-test-password')
        self.client = APIClient()
        self.client.force_authenticate(user)
        self.departure = timezone.now() + timedelta(days=1)
        self.deadline = self.departure + timedelta(days=3)
        self.vessel = Vessel.objects.create(
            vessel_id='VESSEL-TEST-1', name='Test vessel', vessel_type='Bulk Carrier',
            deadweight_tonnage=2000, cargo_capacity=1000, cargo_capacity_unit='t',
            max_draft=12, length=100, breadth=20, service_speed=12, fuel_type='VLSFO',
            sfoc=180, base_fuel_rate_kg_per_hour=500, aux_fuel_rate_kg_per_hour=40,
            operational_status='Active',
        )

    def create_cargo(self, cargo_id, maximum_draft=15):
        return Cargo.objects.create(
            cargo_id=cargo_id, cargo_type='Dry bulk', weight_tonnes=400,
            origin='Port A', destination='Port B',
            required_delivery_date=(self.deadline + timedelta(days=1)).date(),
            max_allowable_draft_m=maximum_draft,
        )

    def voyage_payload(self, cargo):
        return {
            'voyageId': 'VOYAGE-TEST-1',
            'vesselId': str(self.vessel.id),
            'cargoIds': [str(cargo.id)],
            'originPort': 'Port A',
            'destinationPort': 'Port B',
            'departureTime': self.departure.isoformat(),
            'requiredDeliveryDate': self.deadline.isoformat(),
            'status': 'Planned',
            'segments': [{
                'segmentOrder': 1,
                'originWaypoint': 'Port A',
                'destinationWaypoint': 'Port B',
                'distanceNm': 120,
                'plannedSpeedKnots': 12,
            }],
        }

    def test_voyage_research_prediction(self):
        payload = self.voyage_payload(self.create_cargo('CARGO-ML'))
        payload['segments'].append(dict(payload['segments'][0], segmentOrder=2,
                                        distanceNm=140, plannedSpeedKnots=14))
        voyage = self.client.post('/api/voyages/', payload, format='json').json()
        url = '/api/predictions/fuel/voyage/'
        data = dict(voyageId=voyage['id'], price=80, factor=3, segments=[
            dict(segmentOrder=i, shaftPowerW=15000000, depthM=100, bearingDeg=90)
            for i in (2, 1)
        ])
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertFalse(result['operationalUse'])
        self.assertEqual(result['hours'], 20)
        self.assertEqual(result['fuelType'], 'VLSFO')
        self.assertAlmostEqual(result['fuel'] * result['price'], result['cost'])
        self.assertAlmostEqual(result['fuel'] * result['factor'], result['co2'])
        self.assertAlmostEqual(result['segments'][1]['speedMps'], 14 * 1852 / 3600)
        self.assertAlmostEqual(result['segments'][1]['fuel'], 30623.48, places=2)
        self.assertEqual(result['fuel'], sum(row['fuel'] for row in result['segments']))
        data['segments'].pop()
        self.assertEqual(self.client.post(url, data, format='json').status_code, 400)

    def test_exact_fleet_search(self):
        url = '/api/optimization/fleet-scenario/'
        payload = self.voyage_payload(self.create_cargo('C1'))
        vid = self.client.post('/api/voyages/', payload, format='json').json()['id']
        data = dict(voyageIds=[vid], fuels={'VLSFO': dict(price=80, factor=3)})
        def compare():
            response = self.client.post(url, data, format='json')
            self.assertEqual(response.status_code, 200, response.content)
            return response.json()
        self.assertEqual(compare()['plans'][0]['fuel'], 5400)
        other = Vessel.objects.get(pk=self.vessel.pk)
        other.pk = None
        other.vessel_id = 'SHIP2'
        other.base_fuel_rate_kg_per_hour = 400
        other.save()
        plans = compare()['plans']
        self.assertEqual([p['pareto'] for p in plans], [True, False])
        self.assertEqual(plans[0]['cost'], 4400 * 80)
        row = plans[0]['assignments'][0]
        self.assertEqual(row['fuelType'], 'VLSFO')
        self.assertEqual(row['fuel'] * row['price'], row['cost'])
        self.assertEqual(row['fuel'] * row['factor'], row['co2'])
        payload.update(voyageId='V2', vesselId=None, cargoIds=[str(self.create_cargo('C2').pk)])
        data['voyageIds'].append(self.client.post('/api/voyages/', payload, format='json').json()['id'])
        result = compare()
        self.assertEqual(len(result['plans']), 2)
        self.assertEqual(result['scheduleConflicts'], 2)
        other.cargo_capacity = 10
        other.save()
        result = compare()
        self.assertEqual(len(result['rejected']), 2)
        self.assertFalse(result['plans'])

    def test_create_returns_camel_case_contract_and_assigns_feasible_cargo(self):
        cargo = self.create_cargo('CARGO-TEST-1')
        response = self.client.post('/api/voyages/', self.voyage_payload(cargo), format='json')

        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()['cargoIds'], [str(cargo.id)])
        self.assertEqual(response.json()['vesselName'], self.vessel.name)
        self.assertEqual(response.json()['totalDistanceNm'], 120)
        self.assertEqual(response.json()['estimatedDurationHours'], 10)
        cargo.refresh_from_db()
        self.assertEqual(str(cargo.assigned_voyage_id), response.json()['id'])

    def test_rejects_vessel_whose_maximum_draft_exceeds_cargo_limit(self):
        cargo = self.create_cargo('CARGO-TEST-2', maximum_draft=10)
        response = self.client.post('/api/voyages/', self.voyage_payload(cargo), format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('draft', str(response.json()).lower())
        self.assertEqual(cargo.assigned_voyage_id, None)

    def test_rejects_volume_cargo_over_m3_capacity(self):
        self.vessel.cargo_capacity_unit = 'm3'
        self.vessel.cargo_capacity = 300
        self.vessel.save(update_fields=['cargo_capacity_unit', 'cargo_capacity'])
        cargo = self.create_cargo('CARGO-TEST-4')
        cargo.volume_m3 = 500
        cargo.save(update_fields=['volume_m3'])

        response = self.client.post('/api/voyages/', self.voyage_payload(cargo), format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('volume capacity', str(response.json()).lower())

    def test_rejects_cargo_on_a_different_route(self):
        cargo = self.create_cargo('CARGO-TEST-5')
        payload = self.voyage_payload(cargo)
        payload['destinationPort'] = 'Port C'

        response = self.client.post('/api/voyages/', payload, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('destination does not match', str(response.json()).lower())

    def test_rejects_cargo_already_assigned_to_another_voyage(self):
        cargo = self.create_cargo('CARGO-TEST-3')
        existing = self.client.post('/api/voyages/', self.voyage_payload(cargo), format='json')
        self.assertEqual(existing.status_code, 201, existing.content)

        second_payload = self.voyage_payload(cargo)
        second_payload['voyageId'] = 'VOYAGE-TEST-2'
        second_payload['departureTime'] = (self.deadline + timedelta(days=1)).isoformat()
        second_payload['requiredDeliveryDate'] = (self.deadline + timedelta(days=4)).isoformat()
        response = self.client.post('/api/voyages/', second_payload, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('already assigned', str(response.json()).lower())

    def test_partial_update_preserves_cargo_when_cargo_ids_are_omitted(self):
        cargo = self.create_cargo('CARGO-TEST-6')
        created = self.client.post('/api/voyages/', self.voyage_payload(cargo), format='json')
        self.assertEqual(created.status_code, 201, created.content)

        response = self.client.patch(
            f"/api/voyages/{created.json()['id']}/",
            {'status': 'In Progress'},
            format='json',
        )

        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()['cargoIds'], [str(cargo.id)])
        cargo.refresh_from_db()
        self.assertEqual(str(cargo.assigned_voyage_id), created.json()['id'])

# Create your tests here.
