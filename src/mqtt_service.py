import paho.mqtt.client as mqtt
import logging
import json
from datetime import datetime
from typing import Callable
from .config import Config
from .models import BoilerState

logger = logging.getLogger(__name__)


class MQTTService:
    def __init__(self, state: BoilerState):
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.state = state

        # Configure auth
        if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
            self.client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)

        # Callbacks
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message

    def connect(self):
        try:
            logger.info(
                f"Connecting to MQTT Broker at {Config.MQTT_BROKER}:{Config.MQTT_PORT}"
            )
            self.client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
            self.client.loop_start()
        except Exception as e:
            logger.critical(f"Failed to connect to MQTT: {e}")
            raise

    def stop(self):
        # Pubblica stato offline prima di disconnettere
        try:
            self.client.publish(f"{Config.HA_NODE_ID}/status", "offline", retain=True)
        except:
            pass
        self.client.loop_stop()
        self.client.disconnect()

    def publish_decision(self, action: str, value: float, reason: str):
        """
        Publishes the decision to the 'boiler/command' topic as structured JSON.
        """
        try:
            topic = "boiler/command"
            payload = {
                "action": action,
                "value": value if action == "set_temperature" else None,
                "reason": reason,
                "timestamp": datetime.now().isoformat(),
            }
            json_payload = json.dumps(payload)
            self.client.publish(topic, json_payload)
            logger.info(f"Published decision to {topic}: {json_payload}")
        except Exception as e:
            logger.error(f"Failed to publish command: {e}")

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        if rc == 0:
            logger.info("Connected to MQTT Broker!")

            # 1. Pubblica Configuration per HA Auto-Discovery
            self._publish_discovery_config()
            
            # 2. Pubblica stato disponibilità
            self.client.publish(f"{Config.HA_NODE_ID}/status", "online", retain=True)

            # 3. Sottoscrizione ai comandi e ai sensori fisici
            topics = [
                ("boiler/temperature", 0),  # Sensore reale/simulato caldaia
                ("boiler/status", 0),
                (Config.TOPIC_CMD_SETPOINT, 0),  # Comando da HA
                (Config.TOPIC_CMD_MODE, 0),  # Comando Modo da HA
            ]
            client.subscribe(topics)
            logger.info(f"Subscribed to: {[t[0] for t in topics]}")
        else:
            logger.error(f"Failed to connect, return code {rc}")

    def _publish_discovery_config(self):
        """Invia il payload di configurazione per far apparire l'entità su HA."""
        # 1. Climate Entity
        discovery_topic = (
            f"{Config.HA_DISCOVERY_PREFIX}/climate/{Config.HA_NODE_ID}/config"
        )

        payload = {
            "name": "Boiler AI Controller",
            "unique_id": f"{Config.HA_NODE_ID}_climate",
            # Topics
            "temp_cmd_t": Config.TOPIC_CMD_SETPOINT,
            "temp_stat_t": Config.TOPIC_STATUS_SETPOINT,
            "curr_temp_t": Config.TOPIC_STATUS_TEMP,
            "mode_cmd_t": Config.TOPIC_CMD_MODE,
            "mode_stat_t": Config.TOPIC_STATUS_MODE,
            # Config
            "modes": ["off", "heat"],
            "min_temp": Config.MIN_TEMP,
            "max_temp": Config.MAX_TEMP,
            "temp_step": 0.5,
            # Device Info
            "device": {
                "identifiers": [Config.HA_NODE_ID],
                "name": "Local Boiler AI",
                "model": "Ollama-v1",
                "manufacturer": "Antigravity DIY",
            },
            "availability_topic": f"{Config.HA_NODE_ID}/status",
            "payload_available": "online",
            "payload_not_available": "offline",
        }

        try:
            self.client.publish(discovery_topic, json.dumps(payload), retain=True)
            logger.info(f"Sent HA Discovery Config (Climate) to {discovery_topic}")
        except Exception as e:
            logger.error(f"Failed to send climate discovery config: {e}")

        # 2. Sensors Discovery
        self._publish_sensors_discovery()

    def _publish_sensors_discovery(self):
        """Pubblica la configurazione dei sensori per Home Assistant."""
        device_info = {
            "identifiers": [Config.HA_NODE_ID],
            "name": "Local Boiler AI",
            "model": "Ollama-v1",
            "manufacturer": "Antigravity DIY",
        }

        sensors = [
            {
                "name": "Boiler Temperature",
                "unique_id": f"{Config.HA_NODE_ID}_temperature",
                "state_topic": Config.TOPIC_STATUS_TEMP,
                "unit_of_measurement": "°C",
                "device_class": "temperature",
            },
            {
                "name": "Boiler Target Temperature",
                "unique_id": f"{Config.HA_NODE_ID}_target_temp",
                "state_topic": Config.TOPIC_STATUS_SETPOINT,
                "unit_of_measurement": "°C",
                "device_class": "temperature",
            },
            {
                "name": "Boiler Status",
                "unique_id": f"{Config.HA_NODE_ID}_status",
                "state_topic": "boiler/status",
                "icon": "mdi:radiator",
            },
            {
                "name": "Boiler Mode",
                "unique_id": f"{Config.HA_NODE_ID}_mode",
                "state_topic": Config.TOPIC_STATUS_MODE,
                "icon": "mdi:thermostat",
            },
        ]

        for sensor in sensors:
            try:
                discovery_topic = (
                    f"{Config.HA_DISCOVERY_PREFIX}/sensor/{sensor['unique_id']}/config"
                )
                payload = {
                    "name": sensor["name"],
                    "unique_id": sensor["unique_id"],
                    "state_topic": sensor["state_topic"],
                    "device": device_info,
                    "availability_topic": f"{Config.HA_NODE_ID}/status",
                    "payload_available": "online",
                    "payload_not_available": "offline",
                }

                # Aggiungi campi opzionali
                if "unit_of_measurement" in sensor:
                    payload["unit_of_measurement"] = sensor["unit_of_measurement"]
                if "device_class" in sensor:
                    payload["device_class"] = sensor["device_class"]
                if "icon" in sensor:
                    payload["icon"] = sensor["icon"]

                self.client.publish(
                    discovery_topic, json.dumps(payload), retain=True
                )
                logger.info(
                    f"Sent HA Discovery Config (Sensor: {sensor['name']}) to {discovery_topic}"
                )
            except Exception as e:
                logger.error(
                    f"Failed to send sensor discovery config for {sensor['name']}: {e}"
                )

    def _on_message(self, client, userdata, msg):
        try:
            topic = msg.topic
            payload = msg.payload.decode()
            logger.debug(f"RX[{topic}]: {payload}")

            # --- Dati dai Sensori (Caldaia Reale/Simulazione) ---
            if topic == "boiler/temperature":
                current_temp = float(payload)
                self.state.temperature = current_temp
                # Rilancia lo stato su HA
                self.client.publish(Config.TOPIC_STATUS_TEMP, str(current_temp))

            elif topic == "boiler/status":
                self.state.status = str(payload)
                # Mappa status caldaia -> HA Mode (semplificato)
                ha_mode = "heat" if "heat" in payload.lower() else "off"
                self.client.publish(Config.TOPIC_STATUS_MODE, ha_mode)

            # --- Comandi da Home Assistant ---
            elif topic == Config.TOPIC_CMD_SETPOINT:
                try:
                    target = float(payload)
                    self.state.ha_target_temp = target
                    self.state.last_ha_update = datetime.now()

                    # Conferma ricezione aggiornando lo stato per HA
                    self.client.publish(Config.TOPIC_STATUS_SETPOINT, str(target))
                    logger.info(f"Received HA Setpoint: {target}")
                except ValueError:
                    pass

            elif topic == Config.TOPIC_CMD_MODE:
                # Gestione basilare ON/OFF
                if payload == "off":
                    # Potremmo implementare logica di spegnimento forzato qui
                    pass
                self.client.publish(Config.TOPIC_STATUS_MODE, payload)

            self.state.last_update = datetime.now()

        except Exception as e:
            logger.error(f"Error processing message on {msg.topic}: {e}")
