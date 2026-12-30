"""Read-only exact and quantum-inspired assignment searches over a small set of planned voyages."""
from decimal import Decimal
from itertools import product
from math import prod

from .fleet_search import qiea, moqpso, dominates
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from vessels.models import Vessel
from voyages.models import Voyage
from voyages.services import validate_assignment, VoyageFeasibilityError


class FuelAssumption(serializers.Serializer):
    price = serializers.DecimalField(max_digits=12, decimal_places=6, min_value=Decimal('0.000001'))
    factor = serializers.DecimalField(max_digits=12, decimal_places=6, min_value=Decimal('0.000001'))


class ScenarioInputs(serializers.Serializer):
    seed = serializers.IntegerField(default=20261208, min_value=0, max_value=2**32 - 1)
    voyageIds = serializers.ListField(child=serializers.UUIDField(), min_length=1, max_length=10)
    fuels = serializers.DictField(child=FuelAssumption(), allow_empty=False)


def evaluate(voyage, cargo, segments, vessel, ids, fuels):
    validate_assignment(vessel, cargo, voyage.departure_time, voyage.required_delivery_date,
                        voyage.origin_port, voyage.destination_port, voyage, replanning_ids=ids)
    if vessel.service_speed <= 0 or vessel.base_fuel_rate_kg_per_hour <= 0 or vessel.aux_fuel_rate_kg_per_hour < 0:
        raise VoyageFeasibilityError('vessel', 'Invalid speed or fuel rate.')
    hours = sum(s.distance_nm / min(s.planned_speed_knots, vessel.service_speed) for s in segments)
    window = voyage.required_delivery_date - voyage.departure_time
    if hours * 3600 > Decimal(str(window.total_seconds())):
        raise VoyageFeasibilityError('deadline', 'Travel time exceeds the delivery window.')
    if vessel.fuel_type not in fuels:
        raise serializers.ValidationError('Supply price and emissions for ' + vessel.fuel_type)
    assumptions = fuels[vessel.fuel_type]
    fuel = hours * (vessel.base_fuel_rate_kg_per_hour + vessel.aux_fuel_rate_kg_per_hour)
    return dict(voyage=voyage.voyage_id, vessel=vessel.vessel_id, name=vessel.name,
                fuelType=vessel.fuel_type, price=assumptions['price'], factor=assumptions['factor'],
                fuel=fuel, co2=fuel * assumptions['factor'], cost=fuel * assumptions['price'], hours=hours)


class FleetScenarioView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        inputs = ScenarioInputs(data=request.data)
        inputs.is_valid(raise_exception=True)
        ids = inputs.validated_data['voyageIds']
        voyages = list(Voyage.objects.filter(pk__in=ids, status='Planned').order_by('departure_time', 'voyage_id')
                       .prefetch_related('cargo_items', 'segments'))
        if len(voyages) != len(ids):
            raise serializers.ValidationError('Choose distinct saved voyages with Planned status.')
        vessels = list(Vessel.objects.order_by('vessel_id'))
        if not vessels:
            raise serializers.ValidationError('Register a vessel first.')
        groups, rejected = [], []
        for voyage in voyages:
            cargo = list(voyage.cargo_items.all())
            segments = list(voyage.segments.all())
            if not cargo or not segments or any(s.distance_nm <= 0 or s.planned_speed_knots <= 0 for s in segments):
                raise serializers.ValidationError(f'{voyage.voyage_id} needs assigned cargo and valid route segments.')
            options = []
            for vessel in vessels:
                try:
                    options.append(evaluate(voyage, cargo, segments, vessel, ids, inputs.validated_data['fuels']))
                except VoyageFeasibilityError as exc:
                    rejected.append(dict(voyage=voyage.voyage_id, vessel=vessel.vessel_id, reason=exc.message))
            groups.append(options)

        combinations = prod(map(len, groups))
        if combinations > 1500:
            raise serializers.ValidationError('Over 1,500 candidate plans. Choose fewer voyages.')
        conflicts = [(i, j) for j, later in enumerate(voyages) for i, earlier in enumerate(voyages[:j])
                     if earlier.required_delivery_date >= later.departure_time]
        plans = []
        keys = ('fuel', 'co2', 'cost', 'hours')
        counts = [len(group) for group in groups]
        objectives = {}
        for decision in product(*(range(n) for n in counts)):
            choice = tuple(group[i] for group, i in zip(groups, decision))
            if any(choice[i]['vessel'] == choice[j]['vessel'] for i, j in conflicts):
                continue
            totals = {key: sum(item[key] for item in choice) for key in keys}
            objectives[decision] = tuple(totals[k] for k in keys)
            plans.append(dict(assignments=choice, decision=decision, **totals))
        plans.sort(key=lambda p: tuple(p[k] for k in keys))
        # Sorting puts every potential dominator before the candidate.
        front = []
        for plan in plans:
            score = objectives[plan['decision']]
            plan['pareto'] = not any(dominates(other, score) for other in front)
            if plan['pareto']:
                front.append(score)
        seed = inputs.validated_data['seed']
        runs = {}
        if plans:
            runs = {name: search(counts, objectives, seed)
                    for name, search in [('QIEA', qiea), ('MO-QPSO', moqpso)]}
        for plan in plans:
            decision = plan.pop('decision')
            plan['foundBy'] = [name for name, run in runs.items() if decision in run.archive]
        return Response(dict(operationalUse=False, plans=plans, rejected=rejected, seed=seed,
                             searches={name: run.report() for name, run in runs.items()},
                             scheduleConflicts=combinations - len(plans)))
