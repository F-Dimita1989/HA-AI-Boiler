import logging
import asyncio
from amqtt.broker import Broker

# Configurazione del Broker Locale
config = {
    "listeners": {
        "default": {
            "type": "tcp",
            "bind": "0.0.0.0:1883",  # Ascolta su tutte le interfacce
        }
    },
    "sys_interval": 10,
    "auth": {
        "allow_anonymous": True,
        "password_file": "",
        "plugins": ["auth_anonymous"],
    },
}


async def start_broker():
    broker = Broker(config)
    await broker.start()
    logging.info("MQTT Broker avviato su porta 1883 (Anonimo)")

    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        await broker.shutdown()


if __name__ == "__main__":
    formatter = (
        "[%(asctime)s] %(name)s {%(filename)s:%(lineno)d} %(levelname)s - %(message)s"
    )
    logging.basicConfig(level=logging.INFO, format=formatter)

    # Windows Selector Policy Fix if needed
    import sys

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    asyncio.run(start_broker())
