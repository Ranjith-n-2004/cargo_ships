from rest_framework import serializers
from .models import WeatherRecord
class WeatherSerializer(serializers.ModelSerializer):
    regionOrPort=serializers.CharField(source='region_or_port')
    windSpeedKnots=serializers.DecimalField(source='wind_speed_knots',max_digits=8,decimal_places=3)
    waveHeightM=serializers.DecimalField(source='wave_height_m',max_digits=8,decimal_places=3)
    recordedAt=serializers.DateTimeField(source='recorded_at')
    routeImpactEvaluation=serializers.CharField(source='route_impact_evaluation')
    dataSource=serializers.CharField(source='data_source')
    class Meta:
        model=WeatherRecord
        fields=('id','regionOrPort','latitude','longitude','windSpeedKnots','waveHeightM','recordedAt','routeImpactEvaluation','dataSource')
