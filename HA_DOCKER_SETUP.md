# Guida Integrazione Home Assistant Docker

Questa guida ti aiuta a integrare il Boiler AI Controller con Home Assistant in esecuzione su Docker.

## Prerequisiti

1. Home Assistant in esecuzione su Docker
2. Addon MQTT Broker (Mosquitto) installato e configurato in Home Assistant
3. Il controller Python installato e configurato

## Passo 1: Configurare MQTT in Home Assistant

### 1.1 Installare l'Addon MQTT Broker

1. Vai su **Impostazioni** → **Componenti aggiuntivi** → **Negozio componenti aggiuntivi**
2. Cerca "Mosquitto broker" e installalo
3. Avvialo e configura username/password (opzionale ma consigliato)

### 1.2 Verificare la Configurazione MQTT

1. Vai su **Impostazioni** → **Dispositivi e servizi** → **MQTT**
2. Verifica che il broker sia configurato e funzionante
3. Se hai configurato username/password, prendi nota di questi valori

## Passo 2: Trovare l'Indirizzo del Broker MQTT

Il broker MQTT di Home Assistant è accessibile in diversi modi a seconda della tua configurazione:

### Opzione A: Home Assistant su Docker (Windows/Mac)
- **MQTT_BROKER**: `host.docker.internal`
- **MQTT_PORT**: `1883` (default)

### Opzione B: Home Assistant su Docker (Linux)
- **MQTT_BROKER**: `localhost` o l'IP del container Docker
- **MQTT_PORT**: `1883` (default)

### Opzione C: MQTT su Container Separato
- **MQTT_BROKER**: IP del container (es. `172.17.0.2`)
- **MQTT_PORT**: `1883` (default)

Per trovare l'IP del container:
```bash
docker inspect <nome_container_ha> | grep IPAddress
```

## Passo 3: Configurare il Controller

1. **Crea il file `.env`**:
   ```bash
   cp .env.example .env
   ```

2. **Modifica `.env`** con i valori corretti:
   ```env
   # Esempio per Windows/Mac con Docker
   MQTT_BROKER=host.docker.internal
   MQTT_PORT=1883
   MQTT_USERNAME=tuo_username  # Se configurato
   MQTT_PASSWORD=tua_password  # Se configurato
   ```

3. **Se MQTT è anonimo** (senza username/password), lascia vuoti:
   ```env
   MQTT_USERNAME=
   MQTT_PASSWORD=
   ```

## Passo 4: Testare la Connessione

Esegui lo script di test per verificare la connessione:

```bash
python test_mqtt_connection.py
```

Questo script:
- Verifica la connessione al broker MQTT
- Controlla se i topic sono accessibili
- Testa l'invio e la ricezione di messaggi

## Passo 5: Avviare il Sistema

1. **Avvia il controller principale**:
   ```bash
   python main.py
   ```

2. Il sistema pubblicherà automaticamente la configurazione MQTT Discovery su:
   ```
   homeassistant/climate/boiler_ai_controller/config
   ```

3. **Verifica in Home Assistant**:
   - Vai su **Impostazioni** → **Dispositivi e servizi**
   - Dovresti vedere un nuovo dispositivo chiamato **"Boiler AI Controller"**
   - Se non appare, ricarica la pagina o riavvia Home Assistant

## Passo 6: Usare il Controller in Home Assistant

Una volta che il dispositivo appare in Home Assistant:

1. **Aggiungi una Card Lovelace**:
   - Vai su **Dashboard** → **Modifica Dashboard**
   - Aggiungi una card di tipo **"Clima"**
   - Seleziona l'entità `climate.boiler_ai_controller_climate`

2. **Controlla la Caldaia**:
   - Imposta la temperatura target usando lo slider
   - Cambia la modalità (heat/off)
   - Monitora la temperatura corrente

## Troubleshooting

### Il dispositivo non appare in Home Assistant

1. **Verifica i log del controller**:
   ```bash
   python main.py
   ```
   Cerca messaggi come "Sent HA Discovery Config"

2. **Verifica MQTT Discovery**:
   - In Home Assistant, vai su **Impostazioni** → **Dispositivi e servizi** → **MQTT**
   - Clicca su **Configura** e verifica che "MQTT Discovery" sia abilitato

3. **Controlla i topic MQTT**:
   - Usa un client MQTT (es. MQTT Explorer) per verificare che i topic siano pubblicati
   - Topic da cercare: `homeassistant/climate/boiler_ai_controller/config`

### Errore di connessione MQTT

1. **Verifica che il broker sia in esecuzione**:
   - In Home Assistant: **Impostazioni** → **Componenti aggiuntivi** → **Mosquitto broker** → Verifica che sia "In esecuzione"

2. **Testa la connessione**:
   ```bash
   python test_mqtt_connection.py
   ```

3. **Verifica firewall/porte**:
   - Assicurati che la porta 1883 sia accessibile
   - Su Windows, potrebbe essere necessario aggiungere un'eccezione nel firewall

### Problemi con host.docker.internal

Se `host.docker.internal` non funziona:

1. **Su Linux**: Usa l'IP del container Docker
2. **Su Windows/Mac**: Verifica che Docker Desktop sia configurato correttamente
3. **Alternativa**: Usa l'IP della macchina host invece di `host.docker.internal`

## Topic MQTT Utilizzati

Il sistema usa i seguenti topic:

### Discovery (Auto-configurazione HA)
- `homeassistant/climate/boiler_ai_controller/config`

### Stato (Pubblicati dal Controller)
- `boiler_ai_controller/status/current_temp` - Temperatura corrente
- `boiler_ai_controller/status/target_temp` - Temperatura target
- `boiler_ai_controller/status/mode` - Modalità (heat/off)

### Comandi (Ricevuti dal Controller)
- `boiler_ai_controller/control/target_temp/set` - Imposta temperatura target
- `boiler_ai_controller/control/mode/set` - Imposta modalità

### Sensori Caldaia (Pubblicati dalla caldaia/simulazione)
- `boiler/temperature` - Temperatura sensore
- `boiler/status` - Stato caldaia
- `boiler/setpoint` - Setpoint corrente

## Note Importanti

- Il controller usa **MQTT Discovery** per auto-configurarsi in Home Assistant
- Se il broker MQTT richiede autenticazione, configura username/password nel file `.env`
- Il sistema entra in modalità manuale (50°C) se Home Assistant non invia comandi per 2 minuti
- Tutti i comandi sono validati dal Safety Monitor (40-65°C)
