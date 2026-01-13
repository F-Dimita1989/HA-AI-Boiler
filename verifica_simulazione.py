"""
Script per verificare che la simulazione stia pubblicando dati
"""
import time
import logging
import paho.mqtt.client as mqtt
from src.config import Config, setup_logging

setup_logging()
logger = logging.getLogger("Verifica_Sim")

messages_received = []

def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        logger.info("✅ Connesso al broker")
        client.subscribe("boiler/temperature")
        client.subscribe("boiler/status")
        client.subscribe("boiler/setpoint")
    else:
        logger.error(f"❌ Errore connessione: {rc}")

def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode()
    timestamp = time.strftime("%H:%M:%S")
    
    if topic == "boiler/temperature":
        logger.info(f"🌡️  [{timestamp}] Temperatura: {payload}°C")
    elif topic == "boiler/status":
        logger.info(f"⚙️  [{timestamp}] Stato: {payload}")
    elif topic == "boiler/setpoint":
        logger.info(f"🎯 [{timestamp}] Setpoint: {payload}°C")
    
    messages_received.append((topic, payload, timestamp))

def main():
    logger.info("=" * 60)
    logger.info("VERIFICA SIMULAZIONE CALDAIA")
    logger.info("=" * 60)
    logger.info("\nAscoltando messaggi MQTT per 30 secondi...")
    logger.info("Se la simulazione è attiva, vedrai aggiornamenti ogni 5 secondi\n")
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
        client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        
        # Ascolta per 30 secondi
        time.sleep(30)
        
        client.loop_stop()
        client.disconnect()
        
        logger.info("\n" + "=" * 60)
        logger.info("RIEPILOGO")
        logger.info("=" * 60)
        logger.info(f"Messaggi ricevuti: {len(messages_received)}")
        
        if len(messages_received) == 0:
            logger.warning("\n❌ Nessun messaggio ricevuto!")
            logger.warning("   La simulazione probabilmente NON è in esecuzione.")
            logger.warning("   Avviala con: python simulation.py")
        else:
            logger.info("\n✅ Simulazione attiva!")
            logger.info("   La temperatura sta cambiando correttamente.")
            
            # Mostra ultimi messaggi
            logger.info("\nUltimi messaggi ricevuti:")
            for topic, payload, ts in messages_received[-6:]:
                logger.info(f"   [{ts}] {topic}: {payload}")
        
    except Exception as e:
        logger.error(f"❌ Errore: {e}")

if __name__ == "__main__":
    main()
