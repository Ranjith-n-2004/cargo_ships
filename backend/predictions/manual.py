"""Phase 7B research inference. Never writes operational predictions."""
import math
from datetime import timedelta
from weather.segment_weather import segment_weather

import pandas as pd
from django.shortcuts import get_object_or_404
from voyages.models import Voyage
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from xgboost.core import XGBoostError

from .ml_services.exceptions import ModelUnavailableError
from .ml_services.model_loader import get_model_metadata, load_model


class Readings(serializers.Serializer):
    shaftPowerW = serializers.FloatField(min_value=0)
    depthM = serializers.FloatField(min_value=0)
    bearingDeg = serializers.FloatField(min_value=0, max_value=360)

    def validate(self, attrs):
        for key, value in attrs.items():
            if not math.isfinite(value) or (value == 0 and key not in ('bearingDeg', 'speedMps')):
                raise serializers.ValidationError({key: 'Enter a finite value in the allowed range.'})
        return attrs


class ManualInputs(Readings):
    speedMps = serializers.FloatField(min_value=0)
    hours = serializers.FloatField(min_value=0)
    price = serializers.FloatField(min_value=0)
    factor = serializers.FloatField(min_value=0)


class ModelError(serializers.ValidationError):
    status_code = 503
    default_detail = 'Phase 7B model unavailable.'


def estimate(x, weather=None):
    known = {
        'Consumer_Total_ShaftPower': x['shaftPowerW'],
        'Environment_SeaFloorDepth': x['depthM'],
        'Ship_Bearing': x['bearingDeg'],
        'Ship_SpeedOverGround': x['speedMps'],
    }
    try:
        features = get_model_metadata()['features']
        if len(features) != 28 or set(features) != set(known) | {f for f in features if f.startswith('Weather_')}:
            raise ModelUnavailableError('Unexpected model schema')
        known.update(weather or {})
        frame = pd.DataFrame([known]).reindex(columns=features)
        rate = float(load_model('XGBoost').predict(frame)[0])
    except (ModelUnavailableError, KeyError, ValueError, XGBoostError):
        raise ModelError()
    fuel = rate * 3600 * x['hours']
    totals = dict(rate=rate, fuel=fuel, cost=fuel*x['price'], co2=fuel*x['factor'])
    if not all(math.isfinite(v) and v >= 0 for v in totals.values()):
        raise serializers.ValidationError('Invalid estimate. Check input ranges.')
    return totals


class ManualFuelView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        inputs = ManualInputs(data=request.data)
        inputs.is_valid(raise_exception=True)
        x = inputs.validated_data
        return Response(dict(**estimate(x), operationalUse=False, missingFeatures=24))


class SegmentInputs(Readings):
    segmentOrder = serializers.IntegerField(min_value=1)


class VoyageInputs(serializers.Serializer):
    voyageId = serializers.UUIDField()
    weatherMode = serializers.ChoiceField(choices=['none', 'replay', 'forecast'], default='none')
    segments = SegmentInputs(many=True, allow_empty=False)
    price = serializers.FloatField(min_value=0)
    factor = serializers.FloatField(min_value=0)

    def validate(self, attrs):
        for field in ('price', 'factor'):
            if not math.isfinite(attrs[field]) or attrs[field] <= 0:
                raise serializers.ValidationError({field: 'Enter a positive finite value.'})
        return attrs


class VoyageFuelView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        inputs = VoyageInputs(data=request.data)
        inputs.is_valid(raise_exception=True)
        x = inputs.validated_data
        voyage = get_object_or_404(Voyage.objects.select_related('vessel'), pk=x['voyageId'])
        segments = list(voyage.segments.order_by('segment_order'))
        readings = {item['segmentOrder']: item for item in x['segments']}
        if not voyage.vessel_id or not segments:
            raise serializers.ValidationError('Assign a vessel and add a route segment first.')
        if len(readings) != len(x['segments']) or set(readings) != {s.segment_order for s in segments}:
            raise serializers.ValidationError('Supply one set of readings for each saved segment.')
        rows = []
        elapsed = 0.0
        for segment in segments:
            knots = float(segment.planned_speed_knots)
            if knots <= 0 or segment.distance_nm <= 0:
                raise serializers.ValidationError('Segment speed and distance must be positive.')
            hours = float(segment.distance_nm) / knots
            speed = knots * 1852 / 3600
            weather, source = {}, None
            if x['weatherMode'] != 'none':
                if elapsed > 24 * 365:
                    raise serializers.ValidationError('Segment start exceeds weather coverage.')
                weather, source = segment_weather(segment, voyage.departure_time + timedelta(hours=elapsed), x['weatherMode'])
            elapsed += hours
            result = estimate(dict(**readings[segment.segment_order], speedMps=speed,
                                   hours=hours, price=x['price'], factor=x['factor']), weather)
            rows.append(dict(segmentOrder=segment.segment_order, speedMps=speed, hours=hours, weather=source, missingFeatures=24-len(weather), **result))
        totals = {key: sum(row[key] for row in rows) for key in ('hours', 'fuel', 'cost', 'co2')}
        if not all(math.isfinite(v) for v in totals.values()):
            raise serializers.ValidationError('Voyage totals exceed the supported range.')
        return Response(dict(segments=rows, operationalUse=False, fuelType=voyage.vessel.fuel_type,
                             vessel=voyage.vessel.name, voyage=voyage.voyage_id,
                             price=x['price'], factor=x['factor'], missingFeatures=max(r["missingFeatures"] for r in rows), **totals))
