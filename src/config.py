import os
import logging
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    # MQTT
    MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
    MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
    MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
    MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")

    # LLM (Ollama Defaults)
    # Default to local Ollama instance
    LLM_API_URL = os.getenv("LLM_API_URL", "http://localhost:11434/api/chat")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-oss:120b")

    # Limits
    MIN_TEMP = 40.0
    MAX_TEMP = 65.0

    # System
    POLLING_INTERVAL = int(os.getenv("POLLING_INTERVAL", 60))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # Home Assistant / MQTT Discovery
    HA_DISCOVERY_PREFIX = "homeassistant"
    HA_NODE_ID = "boiler_ai_controller"

    # Topic for publishing status to HA
    TOPIC_STATUS_TEMP = f"{HA_NODE_ID}/status/current_temp"
    TOPIC_STATUS_SETPOINT = f"{HA_NODE_ID}/status/target_temp"
    TOPIC_STATUS_MODE = f"{HA_NODE_ID}/status/mode"

    # Topic for receiving commands from HA
    TOPIC_CMD_SETPOINT = f"{HA_NODE_ID}/control/target_temp/set"
    TOPIC_CMD_MODE = f"{HA_NODE_ID}/control/mode/set"

    HA_HEARTBEAT_TIMEOUT_SEC = 120
    MANUAL_FALLBACK_TEMP = 50.0


def setup_logging():
    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
