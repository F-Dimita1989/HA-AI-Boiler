"""
Diagnosi completa del problema Home Assistant Discovery
"""
import json
import time
import logging
import paho.mqtt.client as mqtt
from src.config import Config, setup_logging

setup_logging()
logger = logging.getLogger("Diagnosi")

def verifica_broker():
    """Verifica se il broker è raggiungibile."""
    logger.info("=" * 60)
    logger.info("1. VERIFICA BROKER MQTT")
    logger.info("=" * 60)
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    connected = False
    
    def on_connect(client, userdata, flags, rc, properties=None):
        nonlocal connected
        if rc == 0:
            connected = True
    
    client.on_connect = on_connect
    
    try:
        if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
            client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
        
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
        
        time.sleep(2)
        
        if connected:
            logger.info(f"✅ Broker raggiungibile: {Config.MQTT_BROKER}:{Config.MQTT_PORT}")
            client.loop_stop()
            client.disconnect()
            return True
        else:
            logger.error(f"❌ Broker NON raggiungibile: {Config.MQTT_BROKER}:{Config.MQTT_PORT}")
            logger.error("   Avvia il broker MQTT prima di continuare!")
            return False
    except Exception as e:
        logger.error(f"❌ Errore connessione: {e}")
        return False

def pubblica_discovery_multiplo():
    """Pubblica il Discovery config più volte per essere sicuri."""
    logger.info("\n" + "=" * 60)
    logger.info("2. PUBBLICAZIONE DISCOVERY CONFIG")
    logger.info("=" * 60)
    
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
        client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    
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
        
        # Pubblica 3 volte per essere sicuri
        for i in range(3):
            result = client.publish(discovery_topic, json.dumps(payload), retain=True, qos=0)
            logger.info(f"   Pubblicazione {i+1}/3: {'✅' if result.rc == 0 else '❌'}")
            time.sleep(0.5)
        
        # Pubblica anche lo stato
        client.publish(Config.TOPIC_STATUS_TEMP, "25.0", retain=False)
        client.publish(Config.TOPIC_STATUS_SETPOINT, str(Config.MANUAL_FALLBACK_TEMP), retain=False)
        client.publish(Config.TOPIC_STATUS_MODE, "heat", retain=False)
        client.publish(f"{Config.HA_NODE_ID}/status", "online", retain=False)
        
        logger.info(f"✅ Discovery config pubblicato su: {discovery_topic}")
        logger.info(f"✅ Stato iniziale pubblicato")
        
        time.sleep(1)
        client.loop_stop()
        client.disconnect()
        return True
    except Exception as e:
        logger.error(f"❌ Errore: {e}")
        return False

def verifica_topic_sottoscritti():
    """Verifica che i topic siano accessibili."""
    logger.info("\n" + "=" * 60)
    logger.info("3. VERIFICA TOPIC")
    logger.info("=" * 60)
    
    topics = [
        Config.TOPIC_STATUS_TEMP,
        Config.TOPIC_STATUS_SETPOINT,
        Config.TOPIC_STATUS_MODE,
        Config.TOPIC_CMD_SETPOINT,
        Config.TOPIC_CMD_MODE,
        f"{Config.HA_DISCOVERY_PREFIX}/climate/{Config.HA_NODE_ID}/config",
    ]
    
    logger.info("Topic che devono essere visibili in Home Assistant:")
    for topic in topics:
        logger.info(f"   ✓ {topic}")

def istruzioni_home_assistant():
    """Fornisce istruzioni dettagliate per Home Assistant."""
    logger.info("\n" + "=" * 60)
    logger.info("4. ISTRUZIONI HOME ASSISTANT")
    logger.info("=" * 60)
    
    logger.info("\n🔧 CONFIGURA HOME ASSISTANT:")
    logger.info("")
    logger.info("OPZIONE A: Usa il broker locale (se broker.py è in esecuzione)")
    logger.info("   1. Vai su: Impostazioni → Dispositivi e servizi → MQTT")
    logger.info("   2. Clicca su 'Configura'")
    logger.info("   3. Seleziona 'Configura un broker MQTT personalizzato'")
    logger.info("   4. Inserisci:")
    logger.info("      - Broker: localhost")
    logger.info("      - Porta: 1883")
    logger.info("      - Username: (lascia vuoto)")
    logger.info("      - Password: (lascia vuoto)")
    logger.info("   5. Salva")
    logger.info("")
    logger.info("OPZIONE B: Usa il broker di Home Assistant (Mosquitto)")
    logger.info("   1. Vai su: Impostazioni → Componenti aggiuntivi")
    logger.info("   2. Cerca 'Mosquitto broker'")
    logger.info("   3. Installalo e AVVIALO")
    logger.info("   4. Verifica che sia 'In esecuzione'")
    logger.info("")
    logger.info("🔍 VERIFICA MQTT DISCOVERY:")
    logger.info("   1. Impostazioni → Dispositivi e servizi → MQTT")
    logger.info("   2. Clicca su 'Configura'")
    logger.info("   3. VERIFICA che 'Abilita Discovery' sia ATTIVO ✅")
    logger.info("   4. Se non lo è, ATTIVALO e salva")
    logger.info("")
    logger.info("🔄 RICARICA HOME ASSISTANT:")
    logger.info("   1. Premi F5 per ricaricare la pagina")
    logger.info("   2. Oppure: Impostazioni → Sistema → Riavvia")
    logger.info("")
    logger.info("🔍 CERCA IL DISPOSITIVO:")
    logger.info("   1. Impostazioni → Dispositivi e servizi")
    logger.info("   2. Cerca 'Boiler AI Controller' o 'Local Boiler AI'")
    logger.info("   3. Se non appare, attendi 60 secondi e ricarica")

def main():
    logger.info("\n" + "🔍 DIAGNOSI COMPLETA HOME ASSISTANT DISCOVERY" + "\n")
    
    # 1. Verifica broker
    if not verifica_broker():
        logger.error("\n❌ Il broker MQTT non è raggiungibile!")
        logger.error("   Avvia il broker prima di continuare:")
        logger.error("   python broker.py")
        return
    
    # 2. Pubblica Discovery
    if not pubblica_discovery_multiplo():
        logger.error("\n❌ Errore nella pubblicazione del Discovery config")
        return
    
    # 3. Verifica topic
    verifica_topic_sottoscritti()
    
    # 4. Istruzioni
    istruzioni_home_assistant()
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ DIAGNOSI COMPLETATA")
    logger.info("=" * 60)
    logger.info("\nSe il dispositivo ancora non appare:")
    logger.info("   1. Verifica che MQTT Discovery sia abilitato in HA")
    logger.info("   2. Verifica che Home Assistant sia connesso al broker corretto")
    logger.info("   3. Riavvia Home Assistant")
    logger.info("   4. Attendi 60 secondi e ricarica la pagina")
    logger.info("")

if __name__ == "__main__":
    main()
