import json
import logging
import urllib.request
import urllib.error
from typing import Optional, Dict, Any
from .config import Config
from .models import BoilerState, LLMDecision

logger = logging.getLogger(__name__)


class LLMClient:
    """Handles communication with the Local Ollama API (No external libs)."""

    def __init__(self):
        self.api_url = Config.LLM_API_URL
        self.headers = {"Content-Type": "application/json"}

    def get_decision(self, state: BoilerState) -> Optional[LLMDecision]:
        """
        Sends current state to Ollama and parses the response.
        """
        if not state.is_complete:
            logger.warning("State incomplete, skipping LLM request")
            return None

        prompt = self._construct_prompt(state)

        # OLLAMA Chat API Format
        payload = {
            "model": Config.LLM_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an AI Supervisor for a smart boiler system. "
                        "Analyze the provided state and decide the next action based on efficiency and security. "
                        "You MUST output ONLY valid JSON. No other text. "
                        f"Safety Limits: Min {Config.MIN_TEMP}°C, Max {Config.MAX_TEMP}°C. "
                        'JSON Format: {"action": "set_temperature"|"standby"|"no_action", "value": <number or null>, "reason": "<string>"}'
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            "stream": False,
            "format": "json",  # Ollama specific: force JSON mode
            "options": {
                "temperature": 0.1,  # Low temp for deterministic logic
                "num_predict": 200,
            },
        }

        try:
            logger.info(f"Querying Ollama ({Config.LLM_MODEL})...")

            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(self.api_url, data=data, headers=self.headers)

            with urllib.request.urlopen(req, timeout=30) as response:
                response_body = response.read().decode("utf-8")

                logger.debug(f"Ollama Raw Response: {response_body}")

                return self._parse_ollama_response(response_body)

        except urllib.error.URLError as e:
            logger.error(f"Failed to connect to Ollama at {self.api_url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in LLM client: {e}")
            return None

    def _construct_prompt(self, state: BoilerState) -> str:
        return json.dumps(
            {
                "current_temperature": state.temperature,
                "current_setpoint": state.setpoint,
                "boiler_status": state.status,
                "timestamp": state.last_update.isoformat(),
            },
            indent=2,
        )

    def _parse_ollama_response(self, response_body: str) -> Optional[LLMDecision]:
        try:
            response_json = json.loads(response_body)

            # Ollama returns output in 'message' -> 'content'
            content = response_json.get("message", {}).get("content", "")

            # Additional cleanup just in case
            clean_content = content.strip()

            data = json.loads(clean_content)

            # Validate fields
            action = data.get("action")
            if action not in ["set_temperature", "standby", "no_action"]:
                logger.error(f"Invalid action received: {action}")
                return None

            decision = LLMDecision(
                action=action,
                value=float(data.get("value"))
                if data.get("value") is not None
                else 0.0,
                reason=data.get("reason", "No reason provided"),
            )
            return decision
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse inner JSON content: {e}")
            return None
        except Exception as e:
            logger.error(f"Validation error in parsing response: {e}")
            return None
