# 📚 README Tecnico - Boiler AI Controller

## 📋 Indice

1. [Panoramica del Sistema](#panoramica-del-sistema)
2. [Architettura](#architettura)
3. [Tecnologie Utilizzate](#tecnologie-utilizzate)
4. [Struttura del Codice](#struttura-del-codice)
5. [Flusso di Dati](#flusso-di-dati)
6. [Dettagli Tecnici](#dettagli-tecnici)
7. [Pattern e Design Decisions](#pattern-e-design-decisions)

---

## 🎯 Panoramica del Sistema

**Boiler AI Controller** è un sistema di controllo intelligente per caldaie domestiche che utilizza un Large Language Model (LLM) locale (Ollama) per prendere decisioni ottimali sul riscaldamento. Il sistema è progettato per funzionare completamente offline, garantendo privacy e sicurezza.

### Caratteristiche Principali

- 🤖 **Decisioni AI**: Utilizza Ollama (LLM locale) per analizzare lo stato e decidere azioni
- 🔒 **Sicurezza**: Safety Monitor che impedisce comandi pericolosi (40-65°C)
- 🏠 **Integrazione Home Assistant**: Auto-discovery via MQTT
- 🌐 **Dashboard Web**: Interfaccia grafica moderna con aggiornamenti real-time
- 🔄 **Modalità Fallback**: Passa automaticamente a modalità manuale se Home Assistant si disconnette

---

## 🏗️ Architettura

### Diagramma Architetturale

```
┌─────────────────────────────────────────────────────────────┐
│                    HARDWARE LAYER                           │
├─────────────────────────────────────────────────────────────┤
│  Caldaia Reale / Simulatore  →  MQTT Broker (Porta 1883)    │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    LOGIC LAYER                               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐      ┌──────────────┐                    │
│  │   main.py    │◄────►│ BoilerState  │                    │
│  │  (Controller)│      │   (Memory)    │                    │
│  └──────┬───────┘      └──────────────┘                    │
│         │                                                    │
│         ├──► MQTTService ──► MQTT Broker                    │
│         │                                                    │
│         ├──► LLMClient ──► Ollama (localhost:11434)         │
│         │                                                    │
│         └──► SafetyMonitor (Validazione)                   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐      ┌──────────────┐                    │
│  │ web_server  │      │ Home Assistant│                    │
│  │  (FastAPI)  │      │  (MQTT Disc.) │                    │
│  └──────┬──────┘      └──────────────┘                    │
│         │                                                    │
│         └──► WebSocket ──► Browser (localhost:8000)        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Componenti Principali

1. **MQTT Broker**: Trasporta tutti i messaggi tra componenti
2. **Controller (main.py)**: Loop principale di controllo
3. **LLM Client**: Comunica con Ollama per decisioni AI
4. **Safety Monitor**: Valida tutte le decisioni
5. **MQTT Service**: Gestisce comunicazione MQTT
6. **Web Server**: Dashboard web con WebSocket
7. **Home Assistant**: Integrazione opzionale via MQTT Discovery

---

## 🛠️ Tecnologie Utilizzate

### Backend (Python)

| Libreria | Versione | Utilizzo |
|----------|----------|----------|
| **paho-mqtt** | >=1.6.1 | Client MQTT per comunicazione pub/sub |
| **python-dotenv** | >=1.0.0 | Gestione variabili d'ambiente (.env) |
| **amqtt** | >=0.10.1 | Broker MQTT locale (per test/simulazione) |
| **fastapi** | >=0.104.0 | Framework web per dashboard |
| **uvicorn** | >=0.24.0 | Server ASGI per FastAPI |
| **websockets** | >=12.0 | Supporto WebSocket per real-time updates |

### Frontend (Web)

- **HTML5**: Struttura del dashboard
- **CSS3**: Styling moderno con tema scuro
- **JavaScript (Vanilla)**: Logica client-side
- **Chart.js** (CDN): Grafici temperatura in tempo reale
- **WebSocket API**: Aggiornamenti real-time

### AI/ML

- **Ollama**: Runtime LLM locale
- **Modello**: qwen3:8b (consigliato) o altri modelli compatibili
- **API**: REST API di Ollama (http://localhost:11434/api/chat)

### Protocolli

- **MQTT**: Protocollo di messaggistica pub/sub
- **WebSocket**: Comunicazione bidirezionale browser-server
- **REST API**: Endpoint HTTP per stato

---

## 📁 Struttura del Codice

### Organizzazione File

```
ha-boil-term-main/
│
├── main.py                 # Controller principale (entry point)
├── broker.py               # Broker MQTT locale (per test)
├── simulation.py           # Simulatore caldaia
├── mock_ha.py              # Simulatore Home Assistant
├── web_server.py           # Server web FastAPI + WebSocket
├── test_mqtt_connection.py # Script diagnostica MQTT
├── fix_ha_discovery.py     # Script fix Discovery Home Assistant
├── risolvi_ha_mqtt.py      # Script risoluzione problemi HA
├── diagnosi_completa.py    # Diagnostica completa sistema
│
├── src/                    # Moduli core
│   ├── __init__.py
│   ├── config.py           # Configurazione centralizzata
│   ├── models.py           # Data models (BoilerState, LLMDecision)
│   ├── mqtt_service.py     # Servizio MQTT
│   ├── llm_client.py       # Client Ollama
│   └── safety.py           # Safety Monitor
│
├── web/                    # Frontend web
│   ├── index.html          # Dashboard HTML
│   └── static/
│       ├── style.css       # Styling dashboard
│       └── app.js          # Logica JavaScript + WebSocket
│
├── requirements.txt        # Dipendenze Python
├── env.example             # Template configurazione
├── .env                    # Configurazione reale (non in git)
│
└── *.md                    # Documentazione
```

---

## 🔍 Dettagli Tecnici per File

### 1. `main.py` - Controller Principale

**Ruolo**: Orchestratore principale del sistema

**Funzioni Principali**:

```python
def check_connection_status(boiler_state, logger)
```
- **Scopo**: Verifica connessione Home Assistant
- **Logica**: 
  - Calcola tempo dall'ultimo update HA
  - Se > 120 secondi → Modalità Manuale (50°C)
  - Altrimenti → Modalità Online (segue HA)
- **Pattern**: State Machine (Online/Manual)

```python
def determine_target_temperature(boiler_state, logger)
```
- **Scopo**: Determina temperatura target
- **Logica**:
  - Manual Mode → `MANUAL_FALLBACK_TEMP` (50°C)
  - Online Mode → `ha_target_temp` da Home Assistant
  - Fallback → `MANUAL_FALLBACK_TEMP` se HA non ha inviato setpoint

```python
def execute_decision(decision, mqtt_service, logger)
```
- **Scopo**: Esegue decisione LLM dopo validazione
- **Flusso**:
  1. Valida con `SafetyMonitor.validate_decision()`
  2. Se valida → Pubblica su MQTT
  3. Se non valida → Blocca e logga errore

**Loop Principale** (`main()`):
```python
while True:
    1. Sleep(POLLING_INTERVAL)  # Default: 60 secondi
    2. Verifica completezza stato
    3. Check connessione HA
    4. Determina target temperature
    5. Chiedi decisione a LLM
    6. Esegui decisione validata
```

**Tecnologie**:
- `time.sleep()`: Polling interval
- `logging`: Sistema di log strutturato
- Gestione eccezioni con `try/except/finally`

---

### 2. `src/config.py` - Configurazione

**Ruolo**: Centralizza tutta la configurazione

**Classe `Config`**:
- **Pattern**: Singleton-like (tutti i valori sono class attributes)
- **Caricamento**: Usa `python-dotenv` per leggere `.env`
- **Valori Default**: Forniti se variabili d'ambiente mancanti

**Configurazioni Principali**:

```python
# MQTT
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")

# LLM (Ollama)
LLM_API_URL = os.getenv("LLM_API_URL", "http://localhost:11434/api/chat")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen3:8b")

# Safety Limits
MIN_TEMP = 40.0  # Hardcoded per sicurezza
MAX_TEMP = 65.0  # Hardcoded per sicurezza

# Home Assistant Discovery
HA_DISCOVERY_PREFIX = "homeassistant"
HA_NODE_ID = "boiler_ai_controller"
```

**Topic MQTT** (costruiti dinamicamente):
- `{HA_NODE_ID}/status/current_temp` - Temperatura corrente
- `{HA_NODE_ID}/status/target_temp` - Temperatura target
- `{HA_NODE_ID}/status/mode` - Modalità (heat/off)
- `{HA_NODE_ID}/control/target_temp/set` - Comando setpoint
- `{HA_NODE_ID}/control/mode/set` - Comando modalità

**Funzione `setup_logging()`**:
- Configura Python logging module
- Livello da `LOG_LEVEL` env var
- Formato standardizzato

---

### 3. `src/models.py` - Data Models

**Ruolo**: Definisce strutture dati tipizzate

**`BoilerState` (dataclass)**:
```python
@dataclass
class BoilerState:
    temperature: Optional[float] = None
    status: Optional[str] = None
    setpoint: Optional[float] = None
    last_update: datetime = datetime.now()
    
    # Home Assistant state
    last_ha_update: Optional[datetime] = None
    ha_target_temp: Optional[float] = None
    is_manual_mode: bool = False
    
    @property
    def is_complete(self) -> bool:
        """Verifica che tutti i campi richiesti siano popolati"""
```

**Caratteristiche**:
- **Type Hints**: Tutti i campi tipizzati
- **Optional Types**: Usa `Optional[T]` per valori nullable
- **Property**: `is_complete` come computed property
- **Default Values**: Valori di default sensati

**`LLMDecision` (dataclass)**:
```python
@dataclass
class LLMDecision:
    action: Literal["set_temperature", "standby", "no_action"]
    value: float
    reason: str
```

**Caratteristiche**:
- **Literal Types**: `action` limitato a valori specifici
- **Strutturato**: Formato JSON standardizzato per LLM

**Pattern**: Data Transfer Object (DTO)

---

### 4. `src/mqtt_service.py` - Servizio MQTT

**Ruolo**: Gestisce tutta la comunicazione MQTT

**Classe `MQTTService`**:

**Inizializzazione**:
```python
def __init__(self, state: BoilerState):
    self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    self.state = state  # Riferimento condiviso allo stato
```

**Pattern**: Dependency Injection (riceve `BoilerState`)

**Metodi Principali**:

**`connect()`**:
- Connette al broker MQTT
- Avvia `loop_start()` (threading asincrono)
- Gestisce errori con raise

**`_on_connect()` (callback)**:
- Pubblica Discovery config per Home Assistant
- Sottoscrive a topic:
  - `boiler/temperature` - Dati sensore
  - `boiler/status` - Stato caldaia
  - `{NODE_ID}/control/target_temp/set` - Comandi HA
  - `{NODE_ID}/control/mode/set` - Comandi modalità

**`_publish_discovery_config()`**:
- Costruisce payload JSON per MQTT Discovery
- Pubblica su `homeassistant/climate/{NODE_ID}/config`
- **Retain=True**: Il messaggio rimane sul broker
- **Formato**: Compatibile con Home Assistant Climate entity

**`_on_message()` (callback)**:
- Gestisce messaggi in arrivo
- Aggiorna `BoilerState` in base al topic
- Pubblica stato su topic HA per sincronizzazione

**`publish_decision()`**:
- Pubblica decisione LLM su `boiler/command`
- Formato JSON strutturato con action, value, reason, timestamp

**Tecnologie**:
- **paho-mqtt**: Client MQTT standard
- **Callback Pattern**: Event-driven con callbacks
- **Threading**: `loop_start()` usa thread separato

---

### 5. `src/llm_client.py` - Client Ollama

**Ruolo**: Comunica con Ollama per decisioni AI

**Classe `LLMClient`**:

**Metodo Principale `get_decision()`**:

**Flusso**:
1. Verifica che lo stato sia completo
2. Costruisce prompt JSON con stato corrente
3. Crea payload per Ollama Chat API
4. Invia richiesta HTTP POST
5. Parsa risposta JSON
6. Valida e restituisce `LLMDecision`

**Prompt Construction** (`_construct_prompt()`):
```python
{
    "current_temperature": 58.5,
    "current_setpoint": 60.0,
    "boiler_status": "heating",
    "timestamp": "2026-01-13T14:30:00"
}
```

**System Prompt**:
```
"You are an AI Supervisor for a smart boiler system.
Analyze the provided state and decide the next action.
You MUST output ONLY valid JSON.
Safety Limits: Min 40°C, Max 65°C.
JSON Format: {"action": "...", "value": ..., "reason": "..."}"
```

**Ollama API Payload**:
```python
{
    "model": "qwen3:8b",
    "messages": [
        {"role": "system", "content": "..."},
        {"role": "user", "content": "..."}
    ],
    "stream": False,
    "format": "json",  # Forza output JSON
    "options": {
        "temperature": 0.1,  # Bassa per decisioni deterministiche
        "num_predict": 200
    }
}
```

**Parsing Risposta** (`_parse_ollama_response()`):
- Ollama restituisce: `{"message": {"content": "{...}"}}`
- Estrae `content` e fa parse JSON
- Valida `action` contro valori permessi
- Crea `LLMDecision` object

**Tecnologie**:
- **urllib.request**: HTTP client nativo Python (no dipendenze esterne)
- **JSON**: Serializzazione/deserializzazione
- **Error Handling**: Gestisce timeout, errori di rete, JSON malformato

**Timeout**: 30 secondi (configurabile)

---

### 6. `src/safety.py` - Safety Monitor

**Ruolo**: Validazione sicurezza di tutte le decisioni

**Classe `SafetyMonitor`** (tutti metodi statici):

**`validate_decision()`**:
```python
def validate_decision(decision: LLMDecision) -> bool:
    if action == "no_action" or "standby":
        return True  # Azioni safe
    
    if action == "set_temperature":
        if temp > MAX_TEMP (65°C):
            return False  # BLOCCATO
        if temp < MIN_TEMP (40°C):
            return False  # BLOCCATO
        return True
```

**Caratteristiche**:
- **Fail-Safe**: Se non valida → False (blocca)
- **Hard Limits**: 40-65°C hardcoded (non configurabili per sicurezza)
- **Logging**: Logga tutte le violazioni

**Pattern**: Guard Pattern (validazione prima di esecuzione)

**`sanitize_command()`**:
- Attualmente solo restituisce decisione
- Potrebbe essere esteso per "clamp" valori invece di rifiutarli
- Design decision: preferiamo rifiutare che correggere

---

### 7. `web_server.py` - Dashboard Web

**Ruolo**: Server web con interfaccia grafica

**Framework**: FastAPI

**Componenti**:

**`ConnectionManager`**:
- Gestisce connessioni WebSocket multiple
- Mantiene stato condiviso (`current_state`)
- Broadcast a tutti i client connessi

**Flusso WebSocket**:
```
Browser → WebSocket Connect → /ws endpoint
    ↓
Server invia stato iniziale
    ↓
MQTT message → on_mqtt_message() → update_state() → broadcast()
    ↓
Tutti i client ricevono aggiornamento
```

**Integrazione MQTT**:
- Client MQTT separato dal controller
- Sottoscrive agli stessi topic
- Aggiorna `ConnectionManager.current_state`
- Usa `asyncio.run_coroutine_threadsafe()` per bridge sync/async

**Endpoint**:
- `GET /`: Serve `web/index.html`
- `GET /api/status`: REST API per stato corrente
- `WebSocket /ws`: Aggiornamenti real-time + comandi

**Gestione Comandi**:
- Client può inviare `{"action": "set_temperature", "value": 55}`
- Server valida (40-65°C)
- Pubblica su MQTT topic `{NODE_ID}/control/target_temp/set`

**Tecnologie**:
- **FastAPI**: Framework web moderno
- **WebSocket**: Comunicazione bidirezionale
- **StaticFiles**: Servire CSS/JS
- **asyncio**: Programmazione asincrona

---

### 8. `broker.py` - Broker MQTT Locale

**Ruolo**: Broker MQTT per test/sviluppo

**Libreria**: `amqtt` (broker MQTT Python puro)

**Configurazione**:
```python
config = {
    "listeners": {
        "default": {
            "type": "tcp",
            "bind": "0.0.0.0:1883"  # Tutte le interfacce
        }
    },
    "auth": {
        "allow_anonymous": True  # Nessuna autenticazione
    }
}
```

**Caratteristiche**:
- **Anonimo**: Non richiede autenticazione
- **Porta 1883**: Standard MQTT
- **Async**: Usa `asyncio` per gestione connessioni
- **Windows Fix**: `WindowsSelectorEventLoopPolicy` per compatibilità

**Utilizzo**: Solo per test/simulazione. In produzione usa broker dedicato (es. Mosquitto).

---

### 9. `simulation.py` - Simulatore Caldaia

**Ruolo**: Simula comportamento caldaia per test

**Logica Fisica** (`simulate_physics()`):
```python
if status == "heating":
    if current_temp < setpoint:
        current_temp += random.uniform(0.1, 0.3)  # Riscaldamento
    else:
        current_temp -= random.uniform(0.0, 0.1)  # Mantenimento
else:
    current_temp -= random.uniform(0.1, 0.4)  # Raffreddamento
```

**Pubblicazione**:
- Ogni 5 secondi pubblica:
  - `boiler/temperature` - Temperatura corrente
  - `boiler/status` - Stato (heating/idle)
  - `boiler/setpoint` - Setpoint corrente

**Sottoscrizione**:
- `boiler/command` - Riceve comandi dal controller
- Applica setpoint o cambia status

**Pattern**: Publisher-Subscriber

---

### 10. `mock_ha.py` - Simulatore Home Assistant

**Ruolo**: Simula Home Assistant per test

**Comportamento**:
- Pubblica setpoint random ogni 10 secondi
- Pubblica mode="heat" all'avvio
- Simula "heartbeat" continuando a pubblicare

**Topic Utilizzati**:
- `{NODE_ID}/control/target_temp/set` - Setpoint
- `{NODE_ID}/control/mode/set` - Modalità

**Utilizzo**: Test del sistema senza Home Assistant reale

---

## 🔄 Flusso di Dati

### Flusso Completo (Ciclo di Controllo)

```
1. SENSORI → MQTT
   └─> Caldaia pubblica: boiler/temperature, boiler/status
   
2. MQTT → CONTROLLER
   └─> MQTTService._on_message() aggiorna BoilerState
   
3. CONTROLLER → LLM
   └─> main.py chiama llm_client.get_decision(state)
   └─> LLMClient costruisce prompt e invia a Ollama
   
4. LLM → DECISIONE
   └─> Ollama risponde con JSON
   └─> LLMClient parsa e crea LLMDecision
   
5. DECISIONE → SAFETY
   └─> SafetyMonitor.validate_decision()
   └─> Se valida → procede, altrimenti → blocca
   
6. DECISIONE → MQTT
   └─> MQTTService.publish_decision()
   └─> Pubblica su boiler/command
   
7. MQTT → CALDAIA
   └─> Caldaia riceve comando e aggiorna setpoint
```

### Flusso Home Assistant

```
HOME ASSISTANT → MQTT
   └─> Pubblica su {NODE_ID}/control/target_temp/set
   
MQTT → CONTROLLER
   └─> MQTTService._on_message() aggiorna ha_target_temp
   └─> Aggiorna last_ha_update timestamp
   
CONTROLLER → LOGICA
   └─> determine_target_temperature() usa ha_target_temp
   └─> Passa a LLM come setpoint target
```

### Flusso Discovery (Auto-Configurazione)

```
CONTROLLER → MQTT
   └─> MQTTService._publish_discovery_config()
   └─> Pubblica su homeassistant/climate/{NODE_ID}/config
   
MQTT → HOME ASSISTANT
   └─> HA legge Discovery config (se Discovery abilitato)
   └─> Crea automaticamente entità Climate
   
CONTROLLER → MQTT (Stato)
   └─> Pubblica stato su {NODE_ID}/status/*
   └─> HA aggiorna entità con valori reali
```

### Flusso Web Dashboard

```
BROWSER → WEBSOCKET
   └─> Connessione a ws://localhost:8000/ws
   
SERVER → BROWSER
   └─> Invia stato iniziale
   
MQTT → SERVER
   └─> web_server.on_mqtt_message() riceve update
   └─> ConnectionManager.update_state()
   
SERVER → BROWSER (Broadcast)
   └─> ConnectionManager.broadcast() a tutti i client
   └─> Aggiornamento real-time senza refresh
   
BROWSER → SERVER (Comandi)
   └─> Client invia {"action": "set_temperature", "value": 55}
   └─> Server valida e pubblica su MQTT
```

---

## 🎨 Pattern e Design Decisions

### 1. **Separation of Concerns**

Ogni modulo ha una responsabilità singola:
- `mqtt_service.py`: Solo comunicazione MQTT
- `llm_client.py`: Solo comunicazione Ollama
- `safety.py`: Solo validazione sicurezza
- `main.py`: Solo orchestrazione

### 2. **Dependency Injection**

`MQTTService` riceve `BoilerState` nel costruttore:
- Facilita testing
- Evita global state
- Migliore controllo delle dipendenze

### 3. **State Management**

`BoilerState` è un dataclass condiviso:
- Aggiornato da MQTT callbacks
- Letto dal main loop
- Single source of truth

### 4. **Fail-Safe Design**

- Safety Monitor blocca decisioni pericolose
- Modalità manuale se HA si disconnette
- Validazione a più livelli (LLM + Safety)

### 5. **Event-Driven Architecture**

- MQTT callbacks per eventi asincroni
- WebSocket per aggiornamenti real-time
- Polling solo per loop principale (60s)

### 6. **Configuration Management**

- Tutto in `Config` class
- Variabili d'ambiente per override
- Valori default sensati

### 7. **Error Handling**

- Try/except in tutti i punti critici
- Logging strutturato
- Graceful degradation (es. LLM non disponibile)

### 8. **Type Safety**

- Type hints ovunque
- `Optional[T]` per valori nullable
- `Literal` types per valori limitati

---

## 🔐 Sicurezza

### Livelli di Sicurezza

1. **Hard Limits** (Safety Monitor):
   - 40-65°C hardcoded
   - Impossibile bypassare

2. **Validazione Input**:
   - Parsing JSON con validazione
   - Type checking

3. **Network Security**:
   - MQTT può usare TLS (configurabile)
   - Autenticazione opzionale

4. **Privacy**:
   - Tutto locale (Ollama locale)
   - Nessun dato inviato online

---

## 📊 Performance

### Ottimizzazioni

1. **Polling Interval**: 60 secondi (configurabile)
   - Bilanciamento tra responsività e carico

2. **MQTT QoS**:
   - QoS 0 per la maggior parte (best effort)
   - Retain=True solo per Discovery config

3. **WebSocket**:
   - Broadcast solo quando ci sono cambiamenti
   - Gestione connessioni disconnesse

4. **LLM**:
   - Temperature 0.1 (deterministico)
   - num_predict limitato (200 token)

---

## 🧪 Testing

### Script di Test

- `test_mqtt_connection.py`: Verifica connessione MQTT
- `fix_ha_discovery.py`: Pubblica Discovery config
- `diagnosi_completa.py`: Diagnostica completa sistema

### Simulazione

- `simulation.py`: Simula caldaia
- `mock_ha.py`: Simula Home Assistant
- `broker.py`: Broker locale per test

---

## 📝 Note di Implementazione

### Scelte Tecniche

1. **Ollama invece di OpenAI**:
   - Privacy (locale)
   - Costo (gratuito)
   - Controllo completo

2. **MQTT invece di HTTP REST**:
   - Publish/Subscribe più adatto
   - Integrazione Home Assistant nativa
   - Real-time updates

3. **FastAPI invece di Flask**:
   - Supporto WebSocket nativo
   - Type hints
   - Performance migliori

4. **Dataclass invece di class normali**:
   - Meno boilerplate
   - Type hints built-in
   - Immutabilità opzionale

5. **urllib invece di requests**:
   - Nessuna dipendenza esterna
   - Standard library

---

## 🚀 Estensioni Future

### Possibili Migliorie

1. **Persistenza Stato**:
   - Salvare stato su file/DB
   - Ripristino dopo riavvio

2. **Machine Learning**:
   - Training su dati storici
   - Predizione consumo

3. **Multi-Boiler**:
   - Supporto più caldaie
   - Zonizzazione

4. **API REST**:
   - Endpoint per automazioni
   - Integrazione con altri sistemi

5. **Notifiche**:
   - Alert temperatura
   - Notifiche push

---

## 📚 Riferimenti

- **MQTT**: https://mqtt.org/
- **Ollama**: https://ollama.ai/
- **Home Assistant**: https://www.home-assistant.io/
- **FastAPI**: https://fastapi.tiangolo.com/
- **MQTT Discovery**: https://www.home-assistant.io/integrations/mqtt/#mqtt-discovery

---

**Questo README fornisce una panoramica tecnica completa del sistema. Per istruzioni d'uso, vedi `README.md` principale.**
