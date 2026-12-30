from .models import Voyage

class VoyageFeasibilityError(Exception):
    def __init__(self, field, message):
        self.field = field
        self.message = message
        super().__init__(message)

def validate_assignment(vessel, cargo_items, departure_time, delivery_deadline, origin, destination, voyage=None, *, replanning_ids=()):
    if vessel is None:
        return

    if vessel.operational_status not in {'Active', 'Idle', 'In Port'}:
        raise VoyageFeasibilityError('vesselId', 'Selected vessel is not available for assignment.')

    if delivery_deadline <= departure_time:
        raise VoyageFeasibilityError('requiredDeliveryDate', 'Delivery deadline must be after departure.')

    overlap = Voyage.objects.filter(
        vessel=vessel,
        departure_time__lte=delivery_deadline,
        required_delivery_date__gte=departure_time,
    ).exclude(status__in=('Completed', 'Cancelled'))
    if voyage is not None:
        overlap = overlap.exclude(pk=voyage.pk)
    if replanning_ids:
        overlap = overlap.exclude(pk__in=replanning_ids)
    if overlap.exists():
        raise VoyageFeasibilityError('vesselId', 'Vessel already has a voyage scheduled during this time.')

    cargo_items = list(cargo_items)
    weight_tonnes = sum((cargo.weight_tonnes for cargo in cargo_items), start=0)
    if weight_tonnes > vessel.deadweight_tonnage:
        raise VoyageFeasibilityError('cargoIds', 'Selected cargo exceeds vessel deadweight tonnage.')

    if cargo_items:
        unit = vessel.cargo_capacity_unit
        if unit == 't':
            if weight_tonnes > vessel.cargo_capacity:
                raise VoyageFeasibilityError('cargoIds', 'Selected cargo exceeds vessel cargo capacity.')
        elif unit == 'm3':
            if any(cargo.volume_m3 is None for cargo in cargo_items):
                raise VoyageFeasibilityError('cargoIds', 'Cargo volume is required to validate this vessel capacity.')
            volume_m3 = sum((cargo.volume_m3 for cargo in cargo_items), start=0)
            if volume_m3 > vessel.cargo_capacity:
                raise VoyageFeasibilityError('cargoIds', 'Selected cargo exceeds vessel volume capacity.')
        elif unit == 'TEU':
            raise VoyageFeasibilityError('cargoIds', 'Cargo container-equivalent units are required to validate TEU capacity.')
        else:
            raise VoyageFeasibilityError('cargoIds', 'Vessel cargo capacity unit is unsupported.')

    for cargo in cargo_items:
        if cargo.assigned_voyage_id and (voyage is None or cargo.assigned_voyage_id != voyage.id):
            raise VoyageFeasibilityError('cargoIds', f'Cargo {cargo.cargo_id} is already assigned to another voyage.')
        if cargo.origin.strip().casefold() != origin.strip().casefold():
            raise VoyageFeasibilityError('cargoIds', f'Cargo {cargo.cargo_id} origin does not match the voyage.')
        if cargo.destination.strip().casefold() != destination.strip().casefold():
            raise VoyageFeasibilityError('cargoIds', f'Cargo {cargo.cargo_id} destination does not match the voyage.')
        if cargo.required_delivery_date < delivery_deadline.date():
            raise VoyageFeasibilityError('requiredDeliveryDate', f'Voyage deadline is later than cargo {cargo.cargo_id} delivery deadline.')
        if cargo.max_allowable_draft_m is not None and vessel.max_draft > cargo.max_allowable_draft_m:
            raise VoyageFeasibilityError('cargoIds', f'Vessel maximum draft exceeds the limit for cargo {cargo.cargo_id}.')
