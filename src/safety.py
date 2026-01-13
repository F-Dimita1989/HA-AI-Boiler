import logging
from .config import Config
from .models import LLMDecision

logger = logging.getLogger(__name__)


class SafetyMonitor:
    """Enforces hard usage limits on boiler operations."""

    @staticmethod
    def validate_decision(decision: LLMDecision) -> bool:
        """
        Validates the LLM decision against safety constraints.
        Returns True if safe, False otherwise.
        """
        if decision.action == "no_action" or decision.action == "standby":
            return True

        if decision.action == "set_temperature":
            temp = decision.value

            # Check maximum limit
            if temp > Config.MAX_TEMP:
                logger.warning(
                    f"Safety Violation: Requested {temp}°C exceeds MAX {Config.MAX_TEMP}°C"
                )
                return False

            # Check minimum limit
            if temp < Config.MIN_TEMP:
                logger.warning(
                    f"Safety Violation: Requested {temp}°C is below MIN {Config.MIN_TEMP}°C"
                )
                return False

            return True

        logger.error(f"Unknown action received: {decision.action}")
        return False

    @staticmethod
    def sanitize_command(decision: LLMDecision) -> LLMDecision:
        """
        Returns a sanitized version of the decision if needed.
        (Optional: Could clamp values instead of rejecting)
        For this implementation, we reject unsafe values, but this method
        could be expanded to auto-correct.
        """
        return decision
