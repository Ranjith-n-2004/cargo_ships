from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from .models import Cargo
class CargoSerializer(serializers.ModelSerializer):
    cargoId = serializers.CharField(source='cargo_id', max_length=64, validators=[
        UniqueValidator(queryset=Cargo.objects.all(), message='This cargo ID is already registered.')
    ])
    cargoType = serializers.CharField(source='cargo_type')
    weightTonnes = serializers.DecimalField(source='weight_tonnes', max_digits=12, decimal_places=3)
    volumeM3 = serializers.DecimalField(source='volume_m3', max_digits=12, decimal_places=3, allow_null=True)
    requiredDeliveryDate = serializers.DateField(source='required_delivery_date')
    specialHandling = serializers.CharField(source='special_handling', allow_blank=True)
    maxAllowableDraftM = serializers.DecimalField(source='max_allowable_draft_m', max_digits=8, decimal_places=3, allow_null=True)
    assignedVoyageId = serializers.UUIDField(source='assigned_voyage_id', read_only=True)
    def validate(self, attrs):
        weight = attrs.get('weight_tonnes')
        if weight is not None and weight <= 0:
            raise serializers.ValidationError({'weightTonnes': 'Weight must be greater than zero.'})
        volume = attrs.get('volume_m3')
        if volume is not None and volume <= 0:
            raise serializers.ValidationError({'volumeM3': 'Volume must be greater than zero.'})
        draft = attrs.get('max_allowable_draft_m')
        if draft is not None and draft <= 0:
            raise serializers.ValidationError({'maxAllowableDraftM': 'Draft must be greater than zero.'})
        return attrs
    class Meta:
        model = Cargo
        fields = ('id','cargoId','cargoType','weightTonnes','volumeM3','origin','destination','requiredDeliveryDate','specialHandling','maxAllowableDraftM','restrictions','assignedVoyageId')
