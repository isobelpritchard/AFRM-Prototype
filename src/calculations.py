import math

from models import FlightInputs


REL_TOL = 1e-9
ABS_TOL_KG = 1e-9


def at_or_above(value: float, limit: float) -> bool:
    """True if value >= limit, treating values equal within rounding error as equal."""
    return value >= limit or math.isclose(value, limit, rel_tol=REL_TOL, abs_tol=ABS_TOL_KG)


def total_endurance_h(i: FlightInputs) -> float:
    return i.current_fuel_kg / i.fuel_flow_kg_h


def endurance_to_threshold_h(i: FlightInputs) -> float:
    return max(0.0, (i.current_fuel_kg - i.reserve_threshold_kg) / i.fuel_flow_kg_h)


def range_preserving_threshold_km(i: FlightInputs) -> float:
    return endurance_to_threshold_h(i) * i.groundspeed_kmh


def time_to_endpoint_h(i: FlightInputs) -> float:
    return i.route_distance_km / i.groundspeed_kmh

def fuel_required_kg(i: FlightInputs) -> float:
    return time_to_endpoint_h(i) * i.fuel_flow_kg_h


def endpoint_fuel_kg(i: FlightInputs) -> float:
    return i.current_fuel_kg - fuel_required_kg(i)


def margin_kg(i: FlightInputs) -> float:
    """Positive = above threshold, negative = below threshold.

    Exactly 0.0 when the endpoint equals the threshold within tolerance (CR-01).
    """
    endpoint = endpoint_fuel_kg(i)
    if math.isclose(endpoint, i.reserve_threshold_kg, rel_tol=REL_TOL, abs_tol=ABS_TOL_KG):
        return 0.0
    return endpoint - i.reserve_threshold_kg

def fuel_use_difference_kg(i: FlightInputs) -> float:
    """Positive = more fuel used than planned, negative = less."""
    return i.actual_fuel_kg - i.planned_fuel_kg


def check_results_finite(i: FlightInputs) -> None:
    """Raise ValueError if any displayed result is not a finite number (CR-01)."""
    figures = {
        "total endurance": total_endurance_h(i),
        "endurance to threshold": endurance_to_threshold_h(i),
        "range": range_preserving_threshold_km(i),
        "time to endpoint": time_to_endpoint_h(i),
        "fuel required": fuel_required_kg(i),
        "endpoint fuel": endpoint_fuel_kg(i),
        "margin": margin_kg(i),
    }
    not_finite = [name for name, value in figures.items() if not math.isfinite(value)]
    if not_finite:
        raise ValueError("a calculated value is not finite (" + ", ".join(not_finite) + ")")
