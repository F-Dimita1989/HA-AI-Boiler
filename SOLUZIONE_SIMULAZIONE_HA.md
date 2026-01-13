# 🔧 Soluzione: Simulazione su Home Assistant

## Problema Risolto ✅

**Sintomo**: La temperatura si aggiorna su `localhost:8000` (dashboard web) ma non su Home Assistant.

**Causa**: Il controller (`main.py`) non era in esecuzione. Il controller è necessario per:
- Ricevere i dati dalla simulazione (`simulation.py`)
- Pubblicarli sui topic Home Assistant
- Gestire la logica LLM

## Soluzione

### 1. Componenti Necessari

Per far funzionare la simulazione su Home Assistant, devi avere **4 componenti** in esecuzione:

1. **`broker.py`** - Broker MQTT locale
2. **`simulation.py`** - Simula la caldaia (pubblica temperatura ogni 5 secondi)
3. **`main.py`** - Controller principale (rilancia dati su HA)
4. **`web_server.py`** - Dashboard web (opzionale, ma utile)

### 2. Avvio Rapido

**Opzione A: Script automatico**
```bash
start_full_system.bat
```

**Opzione B: Manuale**
Apri 4 terminali separati:
```bash
# Terminale 1: Broker MQTT
python broker.py

# Terminale 2: Simulazione
python simulation.py

# Terminale 3: Controller (IMPORTANTE!)
python main.py

# Terminale 4: Dashboard Web (opzionale)
python web_server.py
```

### 3. Verifica Funzionamento

**Verifica che il controller pubblichi su HA:**
```bash
python verifica_ha_pubblicazione.py
```

Dovresti vedere:
- ✅ Messaggi Home Assistant: > 0
- ✅ Temperatura che cambia ogni 5 secondi

**Se non vedi messaggi HA:**
- Verifica che `main.py` sia in esecuzione
- Controlla i log del controller per errori

### 4. Forza Aggiornamento Home Assistant

Se Home Assistant non mostra ancora il dispositivo:

```bash
python forza_aggiornamento_ha.py
```

Poi in Home Assistant:
1. Vai su **Settings → Devices & Services → MQTT**
2. Clicca su **"Configure"** o **"Reload"**
3. Oppure **riavvia Home Assistant**

### 5. Flusso Dati

```
SIMULAZIONE → MQTT → CONTROLLER → HOME ASSISTANT
     ↓              ↓                ↓
simulation.py   broker.py        main.py
  (pubblica)   (routing)    (rilancia su HA)
```

**Dettaglio:**
1. `simulation.py` pubblica su `boiler/temperature` ogni 5 secondi
2. `main.py` riceve questi dati e li rilancia su:
   - `boiler_ai_controller/status/current_temp` (per HA)
   - `boiler_ai_controller/status/mode` (per HA)
   - `boiler_ai_controller/status/target_temp` (per HA)
3. Home Assistant legge questi topic e mostra i dati

### 6. Troubleshooting

**Problema: Dashboard web funziona, HA no**
- ✅ Verifica che `main.py` sia in esecuzione
- ✅ Esegui `python verifica_ha_pubblicazione.py`
- ✅ Esegui `python forza_aggiornamento_ha.py`

**Problema: Nessun dato su nessun componente**
- ✅ Verifica che `broker.py` sia in esecuzione
- ✅ Verifica che `simulation.py` sia in esecuzione
- ✅ Esegui `python verifica_simulazione.py`

**Problema: Home Assistant non vede il dispositivo**
- ✅ Verifica che MQTT Discovery sia abilitato in HA
- ✅ Verifica che HA sia connesso al broker corretto (`localhost:1883` o `host.docker.internal:1883` se HA è in Docker)
- ✅ Esegui `python forza_aggiornamento_ha.py`
- ✅ Riavvia Home Assistant

### 7. Script Utili

- `verifica_simulazione.py` - Verifica che la simulazione pubblichi dati
- `verifica_ha_pubblicazione.py` - Verifica che il controller pubblichi su HA
- `forza_aggiornamento_ha.py` - Forza pubblicazione Discovery config su HA
- `test_mqtt_connection.py` - Test connessione MQTT generale

## Stato Attuale ✅

- ✅ Broker MQTT: Attivo
- ✅ Simulazione: Attiva (temperatura cambia ogni 5 secondi)
- ✅ Controller: Attivo (pubblica su HA)
- ✅ Dashboard Web: Attiva (http://localhost:8000)
- ✅ Home Assistant: Configurazione pubblicata

**Ora la temperatura dovrebbe aggiornarsi anche su Home Assistant!** 🎉
