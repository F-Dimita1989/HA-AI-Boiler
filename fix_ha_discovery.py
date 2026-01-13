"""
Script per forzare la pubblicazione del Discovery config su Home Assistant
e diagnosticare problemi di integrazione.
"""
import json
import time
import logging
import paho.mqtt.client as mqtt
from src.config import Config, setup_logging

setup_logging()
logger = logging.getLogger("HA_Fix")

def publish_discovery_config():
    """Pubblica il Discovery config su MQTT."""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
        client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    
    discovery_topic = f"{Config.HA_DISCOVERY_PREFIX}/climate/{Config.HA_NODE_ID}/config"
    
    # Payload Discovery corretto per Home Assistant
    payload = {
        "name": "Boiler AI Controller",
        "unique_id": f"{Config.HA_NODE_ID}_climate",
        # Topics per comandi
        "temp_cmd_t": Config.TOPIC_CMD_SETPOINT,
        "temp_stat_t": Config.TOPIC_STATUS_SETPOINT,
        "curr_temp_t": Config.TOPIC_STATUS_TEMP,
        "mode_cmd_t": Config.TOPIC_CMD_MODE,
        "mode_stat_t": Config.TOPIC_STATUS_MODE,
        # Configurazione
        "modes": ["off", "heat"],
        "min_temp": Config.MIN_TEMP,
        "max_temp": Config.MAX_TEMP,
        "temp_step": 0.5,
        "initial": 50,
        # Device Info
        "device": {
            "identifiers": [Config.HA_NODE_ID],
            "name": "Local Boiler AI",
            "model": "Ollama-v1",
            "manufacturer": "Antigravity DIY",
        },
        # Availability
        "availability_topic": f"{Config.HA_NODE_ID}/status",
        "payload_available": "online",
        "payload_not_available": "offline",
    }
    
    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        time.sleep(1)
        
        # Pubblica il Discovery config con retain=True
        result = client.publish(
            discovery_topic,
            json.dumps(payload),
            retain=True,
            qos=0
        )
        
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            logger.info(f"✅ Discovery config pubblicato con successo!")
            logger.info(f"   Topic: {discovery_topic}")
            logger.info(f"   Payload: {json.dumps(payload, indent=2)}")
        else:
            logger.error(f"❌ Errore nella pubblicazione: {result.rc}")
        
        # Pubblica anche lo stato iniziale
        logger.info("\n📤 Pubblicando stato iniziale...")
        client.publish(Config.TOPIC_STATUS_TEMP, "0", retain=False)
        client.publish(Config.TOPIC_STATUS_SETPOINT, str(Config.MANUAL_FALLBACK_TEMP), retain=False)
        client.publish(Config.TOPIC_STATUS_MODE, "heat", retain=False)
        client.publish(f"{Config.HA_NODE_ID}/status", "online", retain=False)
        
        time.sleep(2)
        
        client.loop_stop()
        client.disconnect()
        
        logger.info("\n✅ Configurazione inviata!")
        logger.info("\n📋 Prossimi passi:")
        logger.info("   1. Vai su Home Assistant → Impostazioni → Dispositivi e servizi")
        logger.info("   2. Clicca su 'MQTT' → 'Configura'")
        logger.info("   3. Verifica che 'MQTT Discovery' sia abilitato")
        logger.info("   4. Ricarica la pagina o riavvia Home Assistant")
        logger.info("   5. Cerca 'Boiler AI Controller' nei dispositivi")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Errore: {e}")
        return False

def check_mqtt_discovery_enabled():
    """Verifica se MQTT Discovery è abilitato (suggerimenti)."""
    logger.info("\n🔍 Verifica MQTT Discovery in Home Assistant:")
    logger.info("   1. Vai su http://localhost:8123")
    logger.info("   2. Impostazioni → Dispositivi e servizi → MQTT")
    logger.info("   3. Clicca su 'Configura'")
    logger.info("   4. Verifica che 'Abilita Discovery' sia attivo")
    logger.info("   5. Se non lo è, attivalo e salva")

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🔧 FIX HOME ASSISTANT DISCOVERY")
    logger.info("=" * 60)
    logger.info(f"\nBroker: {Config.MQTT_BROKER}:{Config.MQTT_PORT}")
    logger.info(f"Discovery Topic: homeassistant/climate/{Config.HA_NODE_ID}/config\n")
    
    if publish_discovery_config():
        check_mqtt_discovery_enabled()
        logger.info("\n✅ Procedura completata!")
    else:
        logger.error("\n❌ Errore durante la pubblicazione")
