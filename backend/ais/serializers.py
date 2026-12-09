from rest_framework import serializers
from .models import AISRecord
class AISSerializer(serializers.ModelSerializer):
    vesselName=serializers.CharField(source='vessel_name')
    speedOverGroundKnots=serializers.DecimalField(source='speed_over_ground_knots',max_digits=8,decimal_places=3)
    courseOverGroundDeg=serializers.DecimalField(source='course_over_ground_deg',max_digits=7,decimal_places=3)
    headingDeg=serializers.DecimalField(source='heading_deg',max_digits=7,decimal_places=3,allow_null=True)
    navigationStatus=serializers.CharField(source='navigation_status')
    dataSource=serializers.CharField(source='data_source')
    class Meta:
        model=AISRecord
        fields=('id','mmsi','imo','vesselName','latitude','longitude','speedOverGroundKnots','courseOverGroundDeg','headingDeg','navigationStatus','timestamp','dataSource')
