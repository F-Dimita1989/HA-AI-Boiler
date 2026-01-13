"""
Script per diagnosticare e risolvere il problema di connessione MQTT in Home Assistant
"""
import json
import time
import logging
import paho.mqtt.client as mqtt
from src.config import Config, setup_logging

setup_logging()
logger = logging.getLogger("HA_MQTT_Fix")

def test_broker_anonimo():
    """Testa il broker senza autenticazione."""
    logger.info("=" * 60)
    logger.info("TEST BROKER ANONIMO (senza username/password)")
    logger.info("=" * 60)
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    # NON impostare username/password - broker anonimo
    connected = False
    
    def on_connect(client, userdata, flags, rc, properties=None):
        nonlocal connected
        if rc == 0:
            connected = True
            logger.info("✅ Connessione ANONIMA riuscita!")
        else:
            logger.error(f"❌ Connessione fallita: {rc}")
    
    client.on_connect = on_connect
    
    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        time.sleep(2)
        
        if connected:
            logger.info(f"✅ Il broker accetta connessioni ANONIME")
            client.loop_stop()
            client.disconnect()
            return True
        else:
            logger.error("❌ Il broker NON accetta connessioni anonime")
            return False
    except Exception as e:
        logger.error(f"❌ Errore: {e}")
        return False

def pubblica_discovery_semplice():
    """Pubblica Discovery config in modo semplice."""
    logger.info("\n" + "=" * 60)
    logger.info("PUBBLICAZIONE DISCOVERY CONFIG")
    logger.info("=" * 60)
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    # Broker locale è anonimo - non usare credenziali
    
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
    
    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        time.sleep(1)
        
        # Pubblica 5 volte per essere sicuri
        for i in range(5):
            result = client.publish(discovery_topic, json.dumps(payload), retain=True, qos=0)
            logger.info(f"   Pubblicazione {i+1}/5: {'✅' if result.rc == 0 else '❌'}")
            time.sleep(0.3)
        
        # Pubblica stato
        client.publish(Config.TOPIC_STATUS_TEMP, "25.0", retain=False)
        client.publish(Config.TOPIC_STATUS_SETPOINT, str(Config.MANUAL_FALLBACK_TEMP), retain=False)
        client.publish(Config.TOPIC_STATUS_MODE, "heat", retain=False)
        client.publish(f"{Config.HA_NODE_ID}/status", "online", retain=False)
        
        logger.info("✅ Discovery config pubblicato!")
        
        time.sleep(1)
        client.loop_stop()
        client.disconnect()
        return True
    except Exception as e:
        logger.error(f"❌ Errore: {e}")
        return False

def istruzioni_dettagliate():
    """Fornisce istruzioni dettagliate per Home Assistant."""
    logger.info("\n" + "=" * 60)
    logger.info("ISTRUZIONI PER HOME ASSISTANT")
    logger.info("=" * 60)
    
    logger.info("\n📋 CONFIGURA MQTT IN HOME ASSISTANT:")
    logger.info("")
    logger.info("1. Vai su: http://localhost:8123")
    logger.info("2. Impostazioni → Dispositivi e servizi")
    logger.info("3. Clicca 'Aggiungi integrazione'")
    logger.info("4. Cerca 'MQTT'")
    logger.info("")
    logger.info("5. CONFIGURAZIONE (IMPORTANTE!):")
    logger.info("")
    
    # Determina se è Docker
    logger.info("   Se Home Assistant è in DOCKER:")
    logger.info("   ┌─────────────────────────────────────┐")
    logger.info("   │ Broker: host.docker.internal        │")
    logger.info("   │ Porta: 1883                         │")
    logger.info("   │ Username: (LASCIA VUOTO)           │")
    logger.info("   │ Password: (LASCIA VUOTO)           │")
    logger.info("   └─────────────────────────────────────┘")
    logger.info("")
    logger.info("   Se Home Assistant è LOCALE:")
    logger.info("   ┌─────────────────────────────────────┐")
    logger.info("   │ Broker: localhost o 127.0.0.1        │")
    logger.info("   │ Porta: 1883                         │")
    logger.info("   │ Username: (LASCIA VUOTO)            │")
    logger.info("   │ Password: (LASCIA VUOTO)            │")
    logger.info("   └─────────────────────────────────────┘")
    logger.info("")
    logger.info("⚠️  IMPORTANTE: Lascia VUOTI username e password!")
    logger.info("   Il broker locale è ANONIMO.")
    logger.info("")
    logger.info("6. Clicca 'Invia' o 'Salva'")
    logger.info("")
    logger.info("7. ABILITA DISCOVERY:")
    logger.info("   - Impostazioni → Dispositivi e servizi → MQTT")
    logger.info("   - Clicca 'Configura'")
    logger.info("   - Verifica che 'Abilita Discovery' sia ATTIVO ✅")
    logger.info("   - Se non lo è, ATTIVALO e salva")
    logger.info("")
    logger.info("8. RIAVVIA HOME ASSISTANT:")
    logger.info("   - Impostazioni → Sistema → Riavvia")
    logger.info("   - Attendi 2-3 minuti")
    logger.info("")
    logger.info("9. VERIFICA:")
    logger.info("   - Impostazioni → Dispositivi e servizi")
    logger.info("   - Cerca 'Boiler AI Controller'")
    logger.info("   - Se non appare, attendi 60 secondi e ricarica (F5)")

def main():
    logger.info("\n" + "🔧 RISOLUZIONE CONNESSIONE MQTT HOME ASSISTANT" + "\n")
    
    # Test broker anonimo
    if not test_broker_anonimo():
        logger.error("\n❌ Il broker non accetta connessioni anonime!")
        logger.error("   Verifica che broker.py sia in esecuzione")
        return
    
    # Pubblica Discovery
    if not pubblica_discovery_semplice():
        logger.error("\n❌ Errore nella pubblicazione")
        return
    
    # Istruzioni
    istruzioni_dettagliate()
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ PROCEDURA COMPLETATA")
    logger.info("=" * 60)
    logger.info("\nIl Discovery config è stato pubblicato 5 volte.")
    logger.info("Segui le istruzioni sopra per configurare Home Assistant.")
    logger.info("")

if __name__ == "__main__":
    main()
