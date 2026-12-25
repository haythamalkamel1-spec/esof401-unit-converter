"""Pure conversion logic. No Flask code here, so it is easy to test."""

KM_PER_MILE = 1.609344
KG_PER_POUND = 0.45359237

# Every supported unit belongs to exactly one category.
UNIT_CATEGORY = {
    "km": "distance",
    "mi": "distance",
    "kg": "weight",
    "lb": "weight",
    "c": "temperature",
    "f": "temperature",
}

UNIT_NAMES = {
    "km": "kilometers",
    "mi": "miles",
    "kg": "kilograms",
    "lb": "pounds",
    "c": "°C",
    "f": "°F",
}

# (from_unit, to_unit) -> function that converts the value.
CONVERSIONS = {
    ("km", "mi"): lambda value: value / KM_PER_MILE,
    ("mi", "km"): lambda value: value * KM_PER_MILE,
    ("kg", "lb"): lambda value: value / KG_PER_POUND,
    ("lb", "kg"): lambda value: value * KG_PER_POUND,
    ("c", "f"): lambda value: value * 9 / 5 + 32,
    ("f", "c"): lambda value: (value - 32) * 5 / 9,
}


class ConversionError(ValueError):
    """Raised when the conversion request cannot be done."""


def convert(value, from_unit, to_unit):
    """Convert value between two compatible units and round to 4 decimals."""
    from_unit = from_unit.strip().lower()
    to_unit = to_unit.strip().lower()

    for unit in (from_unit, to_unit):
        if unit not in UNIT_CATEGORY:
            allowed = ", ".join(UNIT_CATEGORY)
            raise ConversionError(f"Unknown unit '{unit}'. Allowed units: {allowed}.")

    if UNIT_CATEGORY[from_unit] != UNIT_CATEGORY[to_unit]:
        raise ConversionError(
            f"Incompatible units: cannot convert {UNIT_CATEGORY[from_unit]} "
            f"({from_unit}) to {UNIT_CATEGORY[to_unit]} ({to_unit})."
        )

    if from_unit == to_unit:
        return round(value, 4)

    return round(CONVERSIONS[(from_unit, to_unit)](value), 4)
