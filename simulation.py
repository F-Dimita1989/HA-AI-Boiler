import paho.mqtt.client as mqtt
import time
import json
import random
import logging

# Config
BROKER = "localhost"
PORT = 1883

logging.basicConfig(level=logging.INFO, format="%(asctime)s - SIM - %(message)s")
logger = logging.getLogger("Simulator")

# Mock State
current_temp = 58.0
setpoint = 60.0
status = "heating"


def on_connect(client, userdata, flags, rc, properties=None):
    logger.info("Simulator connected to broker")
    client.subscribe("boiler/command")


def on_message(client, userdata, msg):
    global setpoint, status
    try:
        payload = json.loads(msg.payload.decode())
        logger.info(f"Ricevuto COMANDO LLM --> {payload}")

        if payload["action"] == "set_temperature":
            setpoint = payload["value"]
            logger.info(f"Nuovo Setpoint applicato: {setpoint}°C")
        elif payload["action"] == "standby":
            status = "idle"
            logger.info("Caldaia in Standby")

    except Exception as e:
        logger.error(f"Errore parsing comando: {e}")


def simulate_physics():
    global current_temp
    # Simulate heating/cooling
    if status == "heating":
        if current_temp < setpoint:
            current_temp += random.uniform(0.1, 0.3)
        else:
            current_temp -= random.uniform(0.0, 0.1)
    else:
        current_temp -= random.uniform(0.1, 0.4)  # Cooling down


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message

    while True:
        try:
            client.connect(BROKER, PORT, 60)
            client.loop_start()
            break
        except:
            logger.warning("Waiting for broker...")
            time.sleep(2)

    logger.info("Starting Boiler Simulation...")

    try:
        while True:
            simulate_physics()

            # Publish sensors
            client.publish("boiler/temperature", f"{current_temp:.2f}")
            client.publish("boiler/status", status)
            client.publish("boiler/setpoint", f"{setpoint:.2f}")

            logger.info(f"Published: Temp={current_temp:.1f}°C, Status={status}")
            time.sleep(5)

    except KeyboardInterrupt:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
