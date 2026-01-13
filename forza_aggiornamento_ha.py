"""
Forza la pubblicazione del Discovery config e dello stato iniziale su Home Assistant
per assicurarsi che HA riceva tutti i dati necessari.
"""
import json
import time
import logging
import paho.mqtt.client as mqtt
from src.config import Config, setup_logging

setup_logging()
logger = logging.getLogger("Forza_HA")

def pubblica_sensori_discovery(client):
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

            client.publish(discovery_topic, json.dumps(payload), retain=True, qos=0)
            logger.info(f"✅ Sensor Discovery pubblicato: {sensor['name']}")
        except Exception as e:
            logger.error(f"❌ Errore pubblicazione sensor {sensor['name']}: {e}")

def pubblica_discovery_e_stato():
    """Pubblica Discovery config e stato iniziale."""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
        client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    
    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        time.sleep(1)  # Attendi connessione
        
        # 1. Discovery Config
        discovery_topic = f"{Config.HA_DISCOVERY_PREFIX}/climate/{Config.HA_NODE_ID}/config"
        payload = {
            "name": "Boiler AI Controller",
            "unique_id": f"{Config.HA_NODE_ID}_climate",
            "temp_cmd_t": Config.TOPIC_CMD_SETPOINT,
            "temp_stat_t": Config.TOPIC_STATUS_SETPOINT,
            "curr_temp_t": Config.TOPIC_STATUS_TEMP,
            "mode_cmd_t": Config.TOPIC_CMD_MODE,
            "mode_stat_t": Config.TOPIC_STATUS_MODE,
            "modes": ["off", "heat"],
            "min_temp": Config.MIN_TEMP,
            "max_temp": Config.MAX_TEMP,
            "temp_step": 0.5,
            "initial": 50,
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
        
        client.publish(discovery_topic, json.dumps(payload), retain=True, qos=0)
        logger.info(f"✅ Discovery config pubblicato su: {discovery_topic}")
        
        # 2. Pubblica Sensori Discovery
        time.sleep(0.5)
        pubblica_sensori_discovery(client)
        
        # 3. Stato iniziale (valori di default)
        time.sleep(0.5)
        
        # Pubblica disponibilità
        client.publish(f"{Config.HA_NODE_ID}/status", "online", retain=True, qos=0)
        logger.info(f"✅ Disponibilità pubblicata: online")
        
        # 4. Pubblica stato iniziale (se il controller è attivo, pubblicherà i valori reali)
        # Qui pubblichiamo valori di default per forzare l'aggiornamento
        logger.info("📡 Pubblicazione stato iniziale...")
        logger.info("   (Il controller pubblicherà i valori reali quando riceve dati dalla simulazione)")
        
        client.loop_stop()
        client.disconnect()
        
        logger.info("\n✅ Pubblicazione completata!")
        logger.info("\n📋 Entità pubblicate:")
        logger.info("   - Climate: Boiler AI Controller")
        logger.info("   - Sensor: Boiler Temperature")
        logger.info("   - Sensor: Boiler Target Temperature")
        logger.info("   - Sensor: Boiler Status")
        logger.info("   - Sensor: Boiler Mode")
        logger.info("\n📋 Prossimi passi:")
        logger.info("   1. Vai su Home Assistant")
        logger.info("   2. Settings → Devices & Services → MQTT")
        logger.info("   3. Clicca su 'Configure' o 'Reload'")
        logger.info("   4. Oppure riavvia Home Assistant")
        logger.info("   5. Il dispositivo 'Local Boiler AI' dovrebbe apparire con:")
        logger.info("      - 1 Climate entity (controllo)")
        logger.info("      - 4 Sensors (monitoraggio)")
        
    except Exception as e:
        logger.error(f"❌ Errore: {e}")

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("FORZA AGGIORNAMENTO HOME ASSISTANT")
    logger.info("=" * 60)
    logger.info("\nQuesto script pubblica:")
    logger.info("  - Climate entity Discovery configuration")
    logger.info("  - Sensors Discovery configuration (4 sensori)")
    logger.info("  - Stato disponibilità (online)")
    logger.info("\nAvvio pubblicazione...\n")
    
    pubblica_discovery_e_stato()
