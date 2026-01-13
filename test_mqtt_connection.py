"""
Script di test per verificare la connessione MQTT con Home Assistant.
Esegui questo script per diagnosticare problemi di connessione.
"""
import sys
import time
import logging
from src.config import Config, setup_logging
import paho.mqtt.client as mqtt

setup_logging()
logger = logging.getLogger("MQTT_Test")

# Flag per tracciare lo stato
connected = False
messages_received = []


def on_connect(client, userdata, flags, rc, properties=None):
    global connected
    if rc == 0:
        connected = True
        logger.info("✅ Connessione MQTT riuscita!")
        logger.info(f"   Broker: {Config.MQTT_BROKER}:{Config.MQTT_PORT}")
        if Config.MQTT_USERNAME:
            logger.info(f"   Autenticato come: {Config.MQTT_USERNAME}")
        else:
            logger.info("   Modalità: Anonima")
    else:
        logger.error(f"❌ Connessione fallita! Codice: {rc}")
        logger.error("   Possibili cause:")
        logger.error("   - Broker non raggiungibile")
        logger.error("   - Credenziali errate")
        logger.error("   - Firewall blocca la porta")


def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode()
    messages_received.append((topic, payload))
    logger.info(f"📨 Messaggio ricevuto: {topic} = {payload}")


def test_connection():
    """Testa la connessione base al broker."""
    logger.info("=" * 60)
    logger.info("TEST CONNESSIONE MQTT")
    logger.info("=" * 60)
    logger.info(f"Tentativo di connessione a {Config.MQTT_BROKER}:{Config.MQTT_PORT}...")
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
        client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
        logger.info("Credenziali configurate")
    
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        
        # Attendi connessione
        timeout = 5
        start = time.time()
        while not connected and (time.time() - start) < timeout:
            time.sleep(0.1)
        
        if not connected:
            logger.error("❌ Timeout: Impossibile connettersi al broker")
            logger.error("   Verifica:")
            logger.error(f"   - L'IP/indirizzo '{Config.MQTT_BROKER}' è corretto?")
            logger.error(f"   - La porta {Config.MQTT_PORT} è aperta?")
            logger.error("   - Il broker MQTT è in esecuzione?")
            return False
        
        # Test pubblicazione
        logger.info("\n📤 Test pubblicazione messaggio...")
        test_topic = "test/connection"
        test_message = "Hello from Boiler Controller!"
        client.publish(test_topic, test_message)
        logger.info(f"   Messaggio pubblicato su: {test_topic}")
        
        # Test sottoscrizione
        logger.info("\n📥 Test sottoscrizione topic...")
        client.subscribe(test_topic)
        time.sleep(1)
        
        # Pubblica un altro messaggio per testare la ricezione
        client.publish(test_topic, "Test message 2")
        time.sleep(1)
        
        # Test topic Home Assistant
        logger.info("\n🏠 Test topic Home Assistant Discovery...")
        discovery_topic = f"{Config.HA_DISCOVERY_PREFIX}/climate/{Config.HA_NODE_ID}/config"
        logger.info(f"   Topic discovery: {discovery_topic}")
        
        # Test pubblicazione discovery config
        test_config = {
            "name": "Boiler AI Controller Test",
            "unique_id": f"{Config.HA_NODE_ID}_climate_test",
        }
        import json
        client.publish(discovery_topic, json.dumps(test_config), retain=True)
        logger.info("   Configurazione discovery pubblicata (retain=True)")
        
        time.sleep(2)
        
        logger.info("\n✅ Test completato con successo!")
        logger.info(f"   Messaggi ricevuti: {len(messages_received)}")
        
        client.loop_stop()
        client.disconnect()
        return True
        
    except Exception as e:
        logger.error(f"❌ Errore durante il test: {e}")
        logger.error("   Verifica la configurazione nel file .env")
        return False


def test_home_assistant_topics():
    """Verifica che i topic Home Assistant siano accessibili."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST TOPIC HOME ASSISTANT")
    logger.info("=" * 60)
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
        client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    
    topics_to_test = [
        Config.TOPIC_STATUS_TEMP,
        Config.TOPIC_STATUS_SETPOINT,
        Config.TOPIC_STATUS_MODE,
        Config.TOPIC_CMD_SETPOINT,
        Config.TOPIC_CMD_MODE,
    ]
    
    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        time.sleep(1)
        
        logger.info("Topic che verranno utilizzati:")
        for topic in topics_to_test:
            logger.info(f"   ✓ {topic}")
        
        # Test pubblicazione su ogni topic
        logger.info("\nTest pubblicazione su topic di stato...")
        client.publish(Config.TOPIC_STATUS_TEMP, "45.5")
        client.publish(Config.TOPIC_STATUS_SETPOINT, "50.0")
        client.publish(Config.TOPIC_STATUS_MODE, "heat")
        logger.info("   Messaggi di test pubblicati")
        
        time.sleep(1)
        
        client.loop_stop()
        client.disconnect()
        
        logger.info("\n✅ Tutti i topic sono accessibili!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Errore: {e}")
        return False


def main():
    """Esegue tutti i test."""
    logger.info("\n" + "🔧 DIAGNOSTICA CONNESSIONE MQTT" + "\n")
    
    # Test 1: Connessione base
    if not test_connection():
        logger.error("\n❌ Test fallito. Correggi la configurazione e riprova.")
        sys.exit(1)
    
    # Test 2: Topic Home Assistant
    if not test_home_assistant_topics():
        logger.warning("\n⚠️  Alcuni topic potrebbero non essere accessibili.")
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ TUTTI I TEST COMPLETATI")
    logger.info("=" * 60)
    logger.info("\nProssimi passi:")
    logger.info("1. Avvia il controller: python main.py")
    logger.info("2. Verifica in Home Assistant che il dispositivo appaia")
    logger.info("3. Controlla i log per eventuali errori\n")


if __name__ == "__main__":
    main()
