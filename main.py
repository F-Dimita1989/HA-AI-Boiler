import time
import logging
import sys
from datetime import datetime
from src.config import Config, setup_logging
from src.models import BoilerState
from src.mqtt_service import MQTTService
from src.llm_client import LLMClient
from src.safety import SafetyMonitor


def check_connection_status(boiler_state: BoilerState, logger: logging.Logger) -> None:
    """Checks the connection status to Home Assistant and updates the mode."""
    now = datetime.now()
    time_since_last_ha = (
        (now - boiler_state.last_ha_update).total_seconds()
        if boiler_state.last_ha_update
        else 999999
    )

    if time_since_last_ha > Config.HA_HEARTBEAT_TIMEOUT_SEC:
        # CONNECTION LOST -> MANUAL MODE
        if not boiler_state.is_manual_mode:
            logger.warning("Home Assistant Connection LOST! Switching to MANUAL MODE.")
            boiler_state.is_manual_mode = True
    else:
        # CONNECTION OK -> ONLINE MODE
        if boiler_state.is_manual_mode:
            logger.info("Home Assistant Connection RESTORED. Switching to ONLINE MODE.")
            boiler_state.is_manual_mode = False


def determine_target_temperature(
    boiler_state: BoilerState, logger: logging.Logger
) -> float:
    """Determines the target temperature based on the current mode."""
    if boiler_state.is_manual_mode:
        target_temp = Config.MANUAL_FALLBACK_TEMP
    else:
        # Use the target provided by HA
        if boiler_state.ha_target_temp is not None:
            target_temp = boiler_state.ha_target_temp
        else:
            # Fallback if HA is online but hasn't sent a setpoint yet
            target_temp = Config.MANUAL_FALLBACK_TEMP

    return target_temp


def execute_decision(
    decision, mqtt_service: MQTTService, logger: logging.Logger
) -> None:
    """Validates and executes the decision from the LLM."""
    if not decision:
        logger.warning("No valid decision received from LLM. No action taken.")
        return

    # Safety Check
    if SafetyMonitor.validate_decision(decision):
        if decision.action == "no_action":
            logger.info(f"LLM Reasoning: '{decision.reason}'. Standing by.")
        else:
            logger.info(
                f"EXECUTING: {decision.action} -> {decision.value} ({decision.reason})"
            )
            mqtt_service.publish_decision(
                decision.action, decision.value, decision.reason
            )
    else:
        logger.error(f"Decision BLOCKED by Safety Monitor! {decision}")


def main():
    setup_logging()
    logger = logging.getLogger("Main")
    logger.info("Starting LOCAL Boiler Controller (Ollama Backend)...")

    # 1. Initialize State
    boiler_state = BoilerState()

    # 2. Initialize Services
    try:
        mqtt_service = MQTTService(boiler_state)
        llm_client = LLMClient()
    except Exception as e:
        logger.critical(f"Initialization failed: {e}")
        sys.exit(1)

    try:
        # 3. Connect to Infrastructure
        mqtt_service.connect()
        logger.info("System initialized. Entering main control loop.")

        while True:
            time.sleep(Config.POLLING_INTERVAL)
            logger.info(f"Heartbeat - Current State: {boiler_state}")

            # Check state completeness
            if not boiler_state.is_complete:
                logger.warning(
                    "State incomplete (missing sensor data). Skipping cycle."
                )
                continue

            # 4. Check Connection & Mode
            check_connection_status(boiler_state, logger)

            # 5. Determine Target Logic
            target_temp = determine_target_temperature(boiler_state, logger)

            # Enforce target setpoint for LLM context
            boiler_state.setpoint = target_temp

            if boiler_state.is_manual_mode:
                logger.info(f"MANUAL MODE ACTIVE. Target Temp: {target_temp}")

            # 6. Get Decision from Local LLM
            decision = llm_client.get_decision(boiler_state)

            # 7. Execute
            execute_decision(decision, mqtt_service, logger)

    except KeyboardInterrupt:
        logger.info("Stopping controller...")
    except Exception as e:
        logger.error(f"Critical Runtime Error: {e}")
        sys.exit(1)
    finally:
        if "mqtt_service" in locals():
            mqtt_service.stop()
        logger.info("Shutdown complete.")


if __name__ == "__main__":
    main()
