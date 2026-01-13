from dataclasses import dataclass
from typing import Optional, Literal
from datetime import datetime


@dataclass
class BoilerState:
    """Represents the current known state of the boiler."""

    temperature: Optional[float] = None
    status: Optional[str] = None
    setpoint: Optional[float] = None
    last_update: datetime = datetime.now()

    # Home Assistant / Manual Mode State
    last_ha_update: Optional[datetime] = None
    ha_target_temp: Optional[float] = None
    is_manual_mode: bool = False

    @property
    def is_complete(self) -> bool:
        """Returns True if all required fields are populated."""
        return all(
            [
                self.temperature is not None,
                self.status is not None,
                # Setpoint is not strictly required from sensor if we drive it,
                # but good to have for consistency check
                self.setpoint is not None,
            ]
        )


@dataclass
class LLMDecision:
    """Structured response from the LLM."""

    action: Literal["set_temperature", "standby", "no_action"]
    value: float
    reason: str
