"""Pure conversion logic. No Flask code here, so it is easy to test."""

# Each distance unit expressed in meters.
DISTANCE_TO_METERS = {
    "mm": 0.001,
    "cm": 0.01,
    "m": 1.0,
    "km": 1000.0,
    "in": 0.0254,
    "ft": 0.3048,
    "yd": 0.9144,
    "mi": 1609.344,
}

# Each weight unit expressed in kilograms.
WEIGHT_TO_KILOGRAMS = {
    "mg": 0.000001,
    "g": 0.001,
    "kg": 1.0,
    "t": 1000.0,
    "oz": 0.028349523125,
    "lb": 0.45359237,
}

TEMPERATURE_UNITS = ["c", "f", "k"]

SUPPORTED_UNITS = {
    "distance": list(DISTANCE_TO_METERS),
    "weight": list(WEIGHT_TO_KILOGRAMS),
    "temperature": TEMPERATURE_UNITS,
}


class ConversionError(ValueError):
    """Raised when the user asks for an impossible conversion."""


def _convert_with_factors(value, from_unit, to_unit, factors):
    if from_unit not in factors or to_unit not in factors:
        raise ConversionError(
            f"Unsupported unit. Allowed units: {', '.join(factors)}"
        )
    value_in_base_unit = value * factors[from_unit]
    return value_in_base_unit / factors[to_unit]


def _convert_temperature(value, from_unit, to_unit):
    if from_unit not in TEMPERATURE_UNITS or to_unit not in TEMPERATURE_UNITS:
        raise ConversionError(
            f"Unsupported unit. Allowed units: {', '.join(TEMPERATURE_UNITS)}"
        )

    # Step 1: convert the input to Celsius.
    if from_unit == "c":
        celsius = value
    elif from_unit == "f":
        celsius = (value - 32) * 5 / 9
    else:  # kelvin
        celsius = value - 273.15

    if celsius < -273.15:
        raise ConversionError("Temperature is below absolute zero.")

    # Step 2: convert Celsius to the target unit.
    if to_unit == "c":
        return celsius
    if to_unit == "f":
        return celsius * 9 / 5 + 32
    return celsius + 273.15


def convert(category, value, from_unit, to_unit):
    """Convert value from one unit to another inside a category."""
    category = category.lower()
    from_unit = from_unit.lower()
    to_unit = to_unit.lower()

    if category == "distance":
        result = _convert_with_factors(value, from_unit, to_unit, DISTANCE_TO_METERS)
    elif category == "weight":
        result = _convert_with_factors(value, from_unit, to_unit, WEIGHT_TO_KILOGRAMS)
    elif category == "temperature":
        result = _convert_temperature(value, from_unit, to_unit)
    else:
        raise ConversionError(
            f"Unsupported category. Allowed categories: {', '.join(SUPPORTED_UNITS)}"
        )

    return round(result, 6)
