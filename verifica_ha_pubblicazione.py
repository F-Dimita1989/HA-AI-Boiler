"""
Verifica che il controller stia pubblicando dati su Home Assistant
"""
import time
import logging
import paho.mqtt.client as mqtt
from src.config import Config, setup_logging

setup_logging()
logger = logging.getLogger("Verifica_HA")

messages_received = []

def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        logger.info("✅ Connesso al broker")
        # Sottoscrivi ai topic Home Assistant
        topics = [
            Config.TOPIC_STATUS_TEMP,
            Config.TOPIC_STATUS_SETPOINT,
            Config.TOPIC_STATUS_MODE,
            "boiler/temperature",  # Per confronto
        ]
        client.subscribe([(t, 0) for t in topics])
        logger.info(f"Sottoscritto a: {topics}")
    else:
        logger.error(f"❌ Errore connessione: {rc}")

def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode()
    timestamp = time.strftime("%H:%M:%S")
    
    if topic == Config.TOPIC_STATUS_TEMP:
        logger.info(f"🏠 HA [{timestamp}] Temperatura: {payload}°C")
    elif topic == Config.TOPIC_STATUS_SETPOINT:
        logger.info(f"🏠 HA [{timestamp}] Setpoint: {payload}°C")
    elif topic == Config.TOPIC_STATUS_MODE:
        logger.info(f"🏠 HA [{timestamp}] Mode: {payload}")
    elif topic == "boiler/temperature":
        logger.info(f"📡 RAW [{timestamp}] Temperatura: {payload}°C")
    
    messages_received.append((topic, payload, timestamp))

def main():
    logger.info("=" * 60)
    logger.info("VERIFICA PUBBLICAZIONE HOME ASSISTANT")
    logger.info("=" * 60)
    logger.info(f"\nTopic Home Assistant che dovrebbero essere aggiornati:")
    logger.info(f"  - {Config.TOPIC_STATUS_TEMP}")
    logger.info(f"  - {Config.TOPIC_STATUS_SETPOINT}")
    logger.info(f"  - {Config.TOPIC_STATUS_MODE}")
    logger.info("\nAscoltando per 30 secondi...")
    logger.info("Se il controller funziona, vedrai aggiornamenti su questi topic\n")
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
        client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        
        time.sleep(30)
        
        client.loop_stop()
        client.disconnect()
        
        logger.info("\n" + "=" * 60)
        logger.info("RIEPILOGO")
        logger.info("=" * 60)
        
        ha_messages = [m for m in messages_received if m[0].startswith(Config.HA_NODE_ID)]
        raw_messages = [m for m in messages_received if m[0] == "boiler/temperature"]
        
        logger.info(f"Messaggi Home Assistant: {len(ha_messages)}")
        logger.info(f"Messaggi RAW (simulazione): {len(raw_messages)}")
        
        if len(ha_messages) == 0:
            logger.warning("\n❌ PROBLEMA: Il controller NON sta pubblicando su Home Assistant!")
            logger.warning("   La simulazione funziona (vedi messaggi RAW)")
            logger.warning("   Ma il controller non rilancia i dati su HA")
            logger.warning("\n   Possibili cause:")
            logger.warning("   1. Il controller (main.py) non è in esecuzione")
            logger.warning("   2. Il controller non riceve i dati dalla simulazione")
            logger.warning("   3. Il controller non pubblica su topic HA")
        else:
            logger.info("\n✅ Il controller sta pubblicando su Home Assistant!")
            logger.info("   Se Home Assistant non mostra i dati:")
            logger.info("   - Verifica che HA sia connesso al broker corretto")
            logger.info("   - Verifica che MQTT Discovery sia abilitato")
            logger.info("   - Riavvia Home Assistant")
        
        if len(raw_messages) > 0:
            logger.info("\n📡 Dati RAW dalla simulazione (funzionano):")
            for topic, payload, ts in raw_messages[-3:]:
                logger.info(f"   [{ts}] {topic}: {payload}")
        
    except Exception as e:
        logger.error(f"❌ Errore: {e}")

if __name__ == "__main__":
    main()
