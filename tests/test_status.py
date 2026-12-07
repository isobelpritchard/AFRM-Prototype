import math
from dataclasses import replace

import pytest

from models import FlightInputs
from status import FuelStatus, assess_status

# endpoint fuel = 1200 - 400 = 800 kg, threshold 200 kg
EXAMPLE = FlightInputs(1200, 200, 250, 500, 80, 100, 200)


def test_example_meets_criteria():
    assert assess_status(EXAMPLE) == FuelStatus.MEETS_CRITERIA


def test_endpoint_exactly_at_threshold_meets_criteria():
    case = replace(EXAMPLE, reserve_threshold_kg=800)
    assert assess_status(case) == FuelStatus.MEETS_CRITERIA


def test_endpoint_just_below_threshold():
    case = replace(EXAMPLE, reserve_threshold_kg=801)
    assert assess_status(case) == FuelStatus.BELOW_THRESHOLD


def test_endpoint_exactly_zero_is_below_threshold_not_insufficient():
    case = replace(EXAMPLE, current_fuel_kg=400)  # endpoint = 0
    assert assess_status(case) == FuelStatus.BELOW_THRESHOLD


def test_negative_endpoint_is_insufficient():
    case = replace(EXAMPLE, current_fuel_kg=399)  # endpoint = -1
    assert assess_status(case) == FuelStatus.INSUFFICIENT


# CR-01, TC13.1: a non-finite endpoint must never produce a status
def test_nan_endpoint_raises_instead_of_returning_a_status():
    case = replace(EXAMPLE, current_fuel_kg=math.nan)
    with pytest.raises(ValueError):
        assess_status(case)


def test_infinite_endpoint_raises_instead_of_returning_a_status():
    case = replace(EXAMPLE, current_fuel_kg=math.inf, route_distance_km=math.inf)  # inf - inf
    with pytest.raises(ValueError):
        assess_status(case)


def _endpoint_short_of_threshold_by(shortfall_kg, threshold_kg=100.0):
    """Inputs whose endpoint fuel is threshold - shortfall (fuel required is 100 kg)."""
    return FlightInputs(100.0 + threshold_kg - shortfall_kg, 100, 100, 100, 0, 0, threshold_kg)


def test_shortfall_within_tolerance_meets_criteria():
    assert assess_status(_endpoint_short_of_threshold_by(1e-12)) == FuelStatus.MEETS_CRITERIA


def test_shortfall_outside_tolerance_is_below_threshold():
    assert assess_status(_endpoint_short_of_threshold_by(1e-6)) == FuelStatus.BELOW_THRESHOLD


@pytest.mark.parametrize("case", [
    FlightInputs(205.0, 61.1, 52.0, 157.2, 0, 0, 20.29),   
    FlightInputs(389.9, 33.4, 37.8, 359.1, 0, 0, 72.6),   
])
def test_endpoint_equal_to_threshold_on_paper_meets_criteria(case):
    assert assess_status(case) == FuelStatus.MEETS_CRITERIA


def test_endpoint_within_tolerance_of_zero_is_not_insufficient():
    case = replace(EXAMPLE, current_fuel_kg=400 - 1e-12)  
    assert assess_status(case) == FuelStatus.BELOW_THRESHOLD
