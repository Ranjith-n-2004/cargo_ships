from decimal import Decimal
from django.db import transaction
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from vessels.models import Vessel
from cargo.models import Cargo
from .models import Voyage, VoyageSegment
from .services import VoyageFeasibilityError, validate_assignment

class VoyageSegmentSerializer(serializers.ModelSerializer):
    segmentOrder = serializers.IntegerField(source='segment_order', min_value=1)
    originWaypoint = serializers.CharField(source='origin_waypoint')
    destinationWaypoint = serializers.CharField(source='destination_waypoint')
    distanceNm = serializers.DecimalField(source='distance_nm', max_digits=12, decimal_places=3, min_value=Decimal('0.001'))
    plannedSpeedKnots = serializers.DecimalField(source='planned_speed_knots', max_digits=8, decimal_places=3, min_value=Decimal('0.001'))

    class Meta:
        model = VoyageSegment
        fields = ('segmentOrder', 'originWaypoint', 'destinationWaypoint', 'distanceNm', 'plannedSpeedKnots')

class VoyageSerializer(serializers.ModelSerializer):
    voyageId = serializers.CharField(source='voyage_id', max_length=64, validators=[
        UniqueValidator(queryset=Voyage.objects.all(), message='This voyage ID is already registered.')
    ])
    vesselId = serializers.UUIDField(source='vessel_id', allow_null=True, required=False)
    vesselName = serializers.CharField(source='vessel.name', read_only=True)
    cargoIds = serializers.PrimaryKeyRelatedField(
        many=True, source='cargo_items', queryset=Cargo.objects.all(), required=False,
    )
    originPort = serializers.CharField(source='origin_port')
    destinationPort = serializers.CharField(source='destination_port')
    departureTime = serializers.DateTimeField(source='departure_time')
    requiredDeliveryDate = serializers.DateTimeField(source='required_delivery_date')
    segments = VoyageSegmentSerializer(many=True)
    totalDistanceNm = serializers.SerializerMethodField()
    estimatedDurationHours = serializers.SerializerMethodField()

    def get_totalDistanceNm(self, obj):
        return sum(float(segment.distance_nm) for segment in obj.segments.all())

    def get_estimatedDurationHours(self, obj):
        duration = sum(
            float(segment.distance_nm) / float(segment.planned_speed_knots)
            for segment in obj.segments.all()
        )
        return round(duration, 3)

    def _check_assignment(self, vessel_id, cargo_items, departure, deadline, origin, destination, voyage=None, lock=False):
        vessel_query = Vessel.objects
        cargo_query = Cargo.objects
        if lock:
            vessel_query = vessel_query.select_for_update()
            cargo_query = cargo_query.select_for_update()

        vessel = None
        if vessel_id:
            try:
                vessel = vessel_query.get(pk=vessel_id)
            except Vessel.DoesNotExist as exc:
                raise serializers.ValidationError({'vesselId': 'Vessel not found.'}) from exc

        cargo_ids = [cargo.pk for cargo in cargo_items]
        if len(cargo_ids) != len(set(cargo_ids)):
            raise serializers.ValidationError({'cargoIds': 'Cargo selections must be unique.'})
        if lock:
            locked_cargo_items = list(cargo_query.filter(pk__in=cargo_ids))
            if len(locked_cargo_items) != len(cargo_ids):
                raise serializers.ValidationError({'cargoIds': 'One or more selected cargo items no longer exist.'})
            cargo_items = locked_cargo_items

        try:
            validate_assignment(
                vessel=vessel,
                cargo_items=cargo_items,
                departure_time=departure,
                delivery_deadline=deadline,
                origin=origin,
                destination=destination,
                voyage=voyage,
            )
        except VoyageFeasibilityError as exc:
            raise serializers.ValidationError({exc.field: exc.message}) from exc
        return cargo_items

    def validate(self, attrs):
        departure = attrs.get('departure_time', getattr(self.instance, 'departure_time', None))
        deadline = attrs.get('required_delivery_date', getattr(self.instance, 'required_delivery_date', None))
        if departure and deadline and deadline <= departure:
            raise serializers.ValidationError({'requiredDeliveryDate': 'Delivery deadline must be after departure.'})

        segments = attrs.get('segments')
        if segments is not None:
            orders = [segment['segment_order'] for segment in segments]
            if len(orders) != len(set(orders)):
                raise serializers.ValidationError({'segments': 'Segment order values must be unique.'})

        vessel_id = attrs.get('vessel_id', self.instance.vessel_id if self.instance else None)
        cargo_items = attrs.get(
            'cargo_items',
            list(self.instance.cargo_items.all()) if self.instance else [],
        )
        if departure and deadline:
            self._check_assignment(
                vessel_id=vessel_id,
                cargo_items=cargo_items,
                departure=departure,
                deadline=deadline,
                origin=attrs.get('origin_port', getattr(self.instance, 'origin_port', '')),
                destination=attrs.get('destination_port', getattr(self.instance, 'destination_port', '')),
                voyage=self.instance,
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        segments = validated_data.pop('segments')
        cargo_items = validated_data.pop('cargo_items', [])
        departure = validated_data['departure_time']
        deadline = validated_data['required_delivery_date']
        vessel_id = validated_data.get('vessel_id')
        cargo_items = self._check_assignment(
            vessel_id=vessel_id,
            cargo_items=cargo_items,
            departure=departure,
            deadline=deadline,
            origin=validated_data['origin_port'],
            destination=validated_data['destination_port'],
            lock=True,
        )
        voyage = Voyage.objects.create(**validated_data)
        VoyageSegment.objects.bulk_create([
            VoyageSegment(voyage=voyage, **segment) for segment in segments
        ])
        Cargo.objects.filter(pk__in=[cargo.pk for cargo in cargo_items]).update(assigned_voyage=voyage)
        return voyage

    @transaction.atomic
    def update(self, instance, validated_data):
        instance = Voyage.objects.select_for_update().get(pk=instance.pk)
        segments = validated_data.pop('segments', None)
        cargo_items = validated_data.pop('cargo_items', None)
        vessel_id = validated_data.get('vessel_id', instance.vessel_id)
        departure = validated_data.get('departure_time', instance.departure_time)
        deadline = validated_data.get('required_delivery_date', instance.required_delivery_date)
        origin = validated_data.get('origin_port', instance.origin_port)
        destination = validated_data.get('destination_port', instance.destination_port)
        assignment = cargo_items if cargo_items is not None else list(instance.cargo_items.all())
        assignment = self._check_assignment(
            vessel_id=vessel_id,
            cargo_items=assignment,
            departure=departure,
            deadline=deadline,
            origin=origin,
            destination=destination,
            voyage=instance,
            lock=True,
        )
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()

        if segments is not None:
            instance.segments.all().delete()
            VoyageSegment.objects.bulk_create([
                VoyageSegment(voyage=instance, **segment) for segment in segments
            ])

        if cargo_items is not None:
            Cargo.objects.filter(assigned_voyage=instance).update(assigned_voyage=None)
            Cargo.objects.filter(pk__in=[cargo.pk for cargo in assignment]).update(assigned_voyage=instance)
        return instance

    class Meta:
        model = Voyage
        fields = (
            'id', 'voyageId', 'vesselId', 'vesselName', 'cargoIds', 'originPort',
            'destinationPort', 'departureTime', 'requiredDeliveryDate', 'status',
            'segments', 'totalDistanceNm', 'estimatedDurationHours',
        )
