from models import FlightInputs
import calculations as calc
import pytest
from dataclasses import replace

EXAMPLE = FlightInputs(1200, 200, 250, 500, 80, 100, 200)


def test_total_endurance():
    assert calc.total_endurance_h(EXAMPLE) == 6


def test_endurance_to_threshold():
    assert calc.endurance_to_threshold_h(EXAMPLE) == 5


def test_range_preserving_threshold():
    assert calc.range_preserving_threshold_km(EXAMPLE) == 1250


def test_time_to_endpoint():
    assert calc.time_to_endpoint_h(EXAMPLE) == 2

def test_fuel_required():
    assert calc.fuel_required_kg(EXAMPLE) == pytest.approx(400)


def test_endpoint_fuel():
    assert calc.endpoint_fuel_kg(EXAMPLE) == pytest.approx(800)


def test_margin_above_threshold():
    assert calc.margin_kg(EXAMPLE) == pytest.approx(600)


def test_margin_equal_to_threshold():
    case = replace(EXAMPLE, reserve_threshold_kg=800)
    assert calc.margin_kg(case) == pytest.approx(0)


def test_margin_below_threshold():
    case = replace(EXAMPLE, reserve_threshold_kg=1000)
    assert calc.margin_kg(case) == pytest.approx(-200)


def test_negative_endpoint_fuel():
    case = replace(EXAMPLE, current_fuel_kg=300)
    assert calc.endpoint_fuel_kg(case) == pytest.approx(-100)
    assert calc.margin_kg(case) == pytest.approx(-300)    

def test_fuel_use_more_than_planned():
    assert calc.fuel_use_difference_kg(EXAMPLE) == pytest.approx(20)


def test_fuel_use_equal_to_planned():
    case = replace(EXAMPLE, actual_fuel_kg=80)
    assert calc.fuel_use_difference_kg(case) == 0


def test_fuel_use_less_than_planned():
    case = replace(EXAMPLE, actual_fuel_kg=60)
    assert calc.fuel_use_difference_kg(case) == pytest.approx(-20)

def test_threshold_above_fuel_gives_zero_endurance_and_range():
    """Design decision: endurance and range never go negative."""
    case = replace(EXAMPLE, reserve_threshold_kg=1500)
    assert calc.endurance_to_threshold_h(case) == 0
    assert calc.range_preserving_threshold_km(case) == 0


def test_check_results_finite_accepts_normal_inputs():
    calc.check_results_finite(EXAMPLE) 


def test_check_results_finite_names_the_non_finite_figures():
    case = replace(EXAMPLE, fuel_flow_kg_h=1e-320)  
    with pytest.raises(ValueError, match="total endurance"):
        calc.check_results_finite(case)


def test_margin_is_exactly_zero_when_equal_within_tolerance():
    case = FlightInputs(205.0, 61.1, 52.0, 157.2, 0, 0, 20.29)
    assert calc.margin_kg(case) == 0.0


@pytest.mark.parametrize("value, limit, expected", [
    (5.0, 5.0, True),
    (5.0 - 1e-12, 5.0, True),  
    (5.0 - 1e-6, 5.0, False),    
    (5.1, 5.0, True),
    (-0.04, 0.0, False),
    (0.0, 0.0, True),
])
def test_at_or_above(value, limit, expected):
    assert calc.at_or_above(value, limit) is expected
