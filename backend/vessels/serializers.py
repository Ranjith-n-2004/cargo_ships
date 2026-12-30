from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from .models import Vessel

class VesselSerializer(serializers.ModelSerializer):
    vesselId = serializers.CharField(source='vessel_id', max_length=64, validators=[
        UniqueValidator(queryset=Vessel.objects.all(), message='This vessel ID is already registered.')
    ])
    vesselType = serializers.CharField(source='vessel_type')
    deadweightTonnage = serializers.DecimalField(source='deadweight_tonnage', max_digits=12, decimal_places=3)
    cargoCapacity = serializers.DecimalField(source='cargo_capacity', max_digits=12, decimal_places=3)
    cargoCapacityUnit = serializers.CharField(source='cargo_capacity_unit')
    maxDraft = serializers.DecimalField(source='max_draft', max_digits=8, decimal_places=3)
    serviceSpeed = serializers.DecimalField(source='service_speed', max_digits=8, decimal_places=3)
    fuelType = serializers.CharField(source='fuel_type')
    baseFuelRateKgPerHour = serializers.DecimalField(source='base_fuel_rate_kg_per_hour', max_digits=12, decimal_places=3)
    auxFuelRateKgPerHour = serializers.DecimalField(source='aux_fuel_rate_kg_per_hour', max_digits=12, decimal_places=3)
    operationalStatus = serializers.CharField(source='operational_status')
    maxWindSpeedToleranceKnots = serializers.DecimalField(source='max_wind_speed_tolerance_knots', max_digits=8, decimal_places=3, allow_null=True)
    maxWaveHeightToleranceM = serializers.DecimalField(source='max_wave_height_tolerance_m', max_digits=8, decimal_places=3, allow_null=True)
    updatedAt = serializers.DateTimeField(source='updated_at', read_only=True)

    def validate(self, attrs):
        for field in ('deadweight_tonnage','cargo_capacity','max_draft','length','breadth','service_speed','sfoc','base_fuel_rate_kg_per_hour','aux_fuel_rate_kg_per_hour'):
            if field in attrs and attrs[field] is not None and attrs[field] < 0:
                raise serializers.ValidationError({field: 'Value cannot be negative.'})
        return attrs

    class Meta:
        model = Vessel
        fields = ('id','vesselId','name','vesselType','deadweightTonnage','cargoCapacity','cargoCapacityUnit','maxDraft','length','breadth','serviceSpeed','fuelType','sfoc','baseFuelRateKgPerHour','auxFuelRateKgPerHour','operationalStatus','maxWindSpeedToleranceKnots','maxWaveHeightToleranceM','updatedAt')
