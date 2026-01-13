"""
Web Server per interfaccia grafica del Boiler Controller.
Fornisce dashboard web con aggiornamenti real-time via WebSocket.
"""
import asyncio
import json
import logging
from datetime import datetime
from typing import Set, Dict, Any
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
import paho.mqtt.client as mqtt
from src.config import Config
from src.models import BoilerState

logger = logging.getLogger(__name__)

app = FastAPI(title="Boiler AI Controller Dashboard")

# Stato condiviso per WebSocket
class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.current_state: Dict[str, Any] = {
            "temperature": None,
            "setpoint": None,
            "status": None,
            "mode": "unknown",
            "last_update": None,
        }

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast(self, data: Dict[str, Any]):
        """Invia dati a tutti i client connessi."""
        if not self.active_connections:
            return
        
        message = json.dumps(data)
        disconnected = set()
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.warning(f"Error sending to WebSocket: {e}")
                disconnected.add(connection)
        
        # Rimuovi connessioni disconnesse
        for conn in disconnected:
            self.disconnect(conn)

    def update_state(self, **kwargs):
        """Aggiorna lo stato corrente."""
        self.current_state.update(kwargs)
        self.current_state["last_update"] = datetime.now().isoformat()

manager = ConnectionManager()

# MQTT Client per ricevere dati
mqtt_client = None
boiler_state = BoilerState()


def on_mqtt_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        logger.info("MQTT Client connected for Web Server")
        topics = [
            ("boiler/temperature", 0),
            ("boiler/status", 0),
            ("boiler/setpoint", 0),
            (Config.TOPIC_STATUS_TEMP, 0),
            (Config.TOPIC_STATUS_SETPOINT, 0),
            (Config.TOPIC_STATUS_MODE, 0),
        ]
        client.subscribe(topics)
    else:
        logger.error(f"MQTT connection failed: {rc}")


# Event loop per gestire broadcast asincroni
_loop = None

def set_event_loop(loop):
    """Imposta l'event loop per i broadcast."""
    global _loop
    _loop = loop

def on_mqtt_message(client, userdata, msg):
    """Gestisce messaggi MQTT e aggiorna lo stato per il web."""
    try:
        topic = msg.topic
        payload = msg.payload.decode()
        
        if topic == "boiler/temperature" or topic == Config.TOPIC_STATUS_TEMP:
            temp = float(payload)
            manager.update_state(temperature=temp)
            boiler_state.temperature = temp
            
        elif topic == "boiler/setpoint" or topic == Config.TOPIC_STATUS_SETPOINT:
            setpoint = float(payload)
            manager.update_state(setpoint=setpoint)
            boiler_state.setpoint = setpoint
            
        elif topic == "boiler/status":
            manager.update_state(status=payload)
            boiler_state.status = payload
            
        elif topic == Config.TOPIC_STATUS_MODE:
            manager.update_state(mode=payload)
        
        # Broadcast aggiornamento a tutti i client WebSocket
        if _loop and not _loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                manager.broadcast(manager.current_state), _loop
            )
        
    except Exception as e:
        logger.error(f"Error processing MQTT message: {e}")


def setup_mqtt():
    """Configura e avvia il client MQTT."""
    global mqtt_client
    mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    
    if Config.MQTT_USERNAME and Config.MQTT_PASSWORD:
        mqtt_client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    
    mqtt_client.on_connect = on_mqtt_connect
    mqtt_client.on_message = on_mqtt_message
    
    try:
        mqtt_client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)
        mqtt_client.loop_start()
        logger.info("MQTT client started for web server")
    except Exception as e:
        logger.error(f"Failed to connect MQTT: {e}")


@app.on_event("startup")
async def startup_event():
    """Avvia il client MQTT all'avvio."""
    set_event_loop(asyncio.get_event_loop())
    setup_mqtt()


@app.on_event("shutdown")
async def shutdown_event():
    """Chiude le connessioni alla chiusura."""
    if mqtt_client:
        mqtt_client.loop_stop()
        mqtt_client.disconnect()


@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    """Serve la pagina principale del dashboard."""
    return FileResponse("web/index.html")


@app.get("/api/status")
async def get_status():
    """API REST per ottenere lo stato corrente."""
    return manager.current_state


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Endpoint WebSocket per aggiornamenti real-time."""
    await manager.connect(websocket)
    
    # Invia stato iniziale
    await websocket.send_text(json.dumps(manager.current_state))
    
    try:
        while True:
            # Mantieni la connessione aperta e ascolta eventuali comandi dal client
            data = await websocket.receive_text()
            try:
                command = json.loads(data)
                # Gestisci comandi dal client (es. set_temperature)
                if command.get("action") == "set_temperature":
                    temp = command.get("value")
                    if temp and Config.MIN_TEMP <= temp <= Config.MAX_TEMP:
                        # Pubblica comando su MQTT
                        topic = Config.TOPIC_CMD_SETPOINT
                        mqtt_client.publish(topic, str(temp))
                        logger.info(f"Web command: Set temperature to {temp}°C")
                    else:
                        await websocket.send_text(json.dumps({
                            "error": f"Temperature must be between {Config.MIN_TEMP} and {Config.MAX_TEMP}°C"
                        }))
            except json.JSONDecodeError:
                pass  # Ignora messaggi non JSON
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# Monta file statici (CSS, JS)
import os
if os.path.exists("web/static"):
    app.mount("/static", StaticFiles(directory="web/static"), name="static")
else:
    logger.warning("Static files directory 'web/static' not found")


if __name__ == "__main__":
    import uvicorn
    from src.config import setup_logging
    
    setup_logging()
    logger.info("Starting Web Server on http://localhost:8000")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
