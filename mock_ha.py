import time
import logging
import random
import paho.mqtt.client as mqtt
from src.config import Config

# Configura logger
logging.basicConfig(level=logging.INFO, format="%(asctime)s - HA_MOCK - %(message)s")
logger = logging.getLogger("HA_MOCK")

# Nuovi Topic Standard
TOPIC_SET_TEMP = Config.TOPIC_CMD_SETPOINT
TOPIC_SET_MODE = Config.TOPIC_CMD_MODE


def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        logger.info("Connesso al Broker MQTT come Home Assistant Mock")
    else:
        logger.error(f"Errore connessione: {rc}")


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect

    try:
        client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        client.loop_start()
    except Exception as e:
        logger.critical(f"Impossibile connettersi al broker: {e}")
        return

    logger.info("Avvio simulazione Climate Entity...")

    # 1. Simula HA che accende il termostato
    client.publish(TOPIC_SET_MODE, "heat")
    logger.info("HA: Impostato mode='heat'")

    time.sleep(2)

    try:
        while True:
            # Simula un cambio di setpoint ("Slider" dell'UI di Lovelace)
            target_temp = random.choice([45.0, 48.0, 50.0, 52.0, 55.0])

            client.publish(TOPIC_SET_TEMP, str(target_temp))
            logger.info(f"HA: Utente ha impostato Temperatura Target a {target_temp}°C")

            # Manda heartbeat implicito continuando a mandare comandi o ping se necessario
            time.sleep(10)

    except KeyboardInterrupt:
        logger.info("Simulazione interrotta.")
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
