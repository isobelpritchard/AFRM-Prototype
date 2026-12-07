import math
from enum import Enum

from models import FlightInputs
import calculations as calc


class FuelStatus(Enum):
    INSUFFICIENT = "Insufficient fuel to reach endpoint under the model"
    BELOW_THRESHOLD = "Below simulated threshold"
    MEETS_CRITERIA = "Meets simulated criteria"


def assess_status(i: FlightInputs) -> FuelStatus:
    endpoint = calc.endpoint_fuel_kg(i)
    if not math.isfinite(endpoint):
        # NaN or infinity must never fall through to "Meets" (CR-01)
        raise ValueError("Endpoint fuel is not finite; status cannot be assessed.")

    if not calc.at_or_above(endpoint, 0.0):
        return FuelStatus.INSUFFICIENT
    if not calc.at_or_above(endpoint, i.reserve_threshold_kg):
        return FuelStatus.BELOW_THRESHOLD
    return FuelStatus.MEETS_CRITERIA