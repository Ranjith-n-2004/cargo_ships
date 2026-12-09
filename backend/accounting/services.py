"""Pure accounting calculation; callers must provide sourced reference values."""

from decimal import Decimal, InvalidOperation


class AccountingReferenceError(ValueError):
    """Raised when a fuel quantity or sourced accounting reference is invalid."""


def calculate_fuel_accounting(
    fuel_quantity_kg,
    fuel_price_per_kg,
    emission_factor_kg_co2_per_kg,
    *,
    currency,
    fuel_type,
    price_unit,
    price_source,
    emission_factor_unit,
    emission_factor_source,
    valid_from,
    valid_until,
    applicable_at,
):
    """Calculate cost and CO2 with explicit provenance; performs no database writes."""
    values = {}
    for name, raw in (
        ("fuel_quantity_kg", fuel_quantity_kg),
        ("fuel_price_per_kg", fuel_price_per_kg),
        ("emission_factor_kg_co2_per_kg", emission_factor_kg_co2_per_kg),
    ):
        try:
            value = Decimal(str(raw))
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise AccountingReferenceError(f"{name} must be a finite nonnegative number.") from exc
        if not value.is_finite() or value < 0:
            raise AccountingReferenceError(f"{name} must be a finite nonnegative number.")
        values[name] = value

    if not all((currency, fuel_type, price_unit, price_source, emission_factor_unit,
                emission_factor_source, valid_from, valid_until)):
        raise AccountingReferenceError("Currency, fuel type, units, sources and validity interval are required.")
    if price_unit != f"{currency}/kg_fuel":
        raise AccountingReferenceError("price_unit must match the supplied currency per kg_fuel.")
    if emission_factor_unit != "kgCO2/kg_fuel":
        raise AccountingReferenceError("emission_factor_unit must be kgCO2/kg_fuel.")
    if not all(hasattr(value, "tzinfo") and value.tzinfo is not None and value.utcoffset() is not None
               for value in (valid_from, valid_until, applicable_at)):
        raise AccountingReferenceError("Reference validity timestamps must be timezone-aware.")
    if valid_until <= valid_from:
        raise AccountingReferenceError("Reference validity interval must end after it starts.")
    if not valid_from <= applicable_at < valid_until:
        raise AccountingReferenceError("Accounting timestamp falls outside the reference validity interval.")

    quantity = values["fuel_quantity_kg"]
    price = values["fuel_price_per_kg"]
    factor = values["emission_factor_kg_co2_per_kg"]
    return {
        "fuelQuantityKg": quantity,
        "fuelExpenditure": quantity * price,
        "currency": currency,
        "co2EmissionsKg": quantity * factor,
        "provenance": {
            "fuelType": fuel_type,
            "pricePerKg": price,
            "priceUnit": price_unit,
            "priceSource": price_source,
            "emissionFactorKgCo2PerKg": factor,
            "emissionFactorUnit": emission_factor_unit,
            "emissionFactorSource": emission_factor_source,
            "validFrom": valid_from.isoformat(),
            "validUntil": valid_until.isoformat(),
        },
    }
