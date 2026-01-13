# Quick Start - Integrazione Home Assistant

Se hai Home Assistant su `http://localhost:8123`, segui questi passaggi rapidi:

## ✅ Passo 1: Verifica Credenziali MQTT

Il test ha rilevato che il broker MQTT usa l'username `homeassistant`. 

**Trova la password:**
1. Vai su Home Assistant: http://localhost:8123
2. **Impostazioni** → **Componenti aggiuntivi** → **Mosquitto broker**
3. Clicca su **Configurazione** o **Log**
4. Cerca la password MQTT (potrebbe essere generata automaticamente)

## ✅ Passo 2: Crea il file .env

```bash
cp env.example .env
```

Poi modifica `.env` e aggiungi la password:

```env
MQTT_BROKER=localhost
MQTT_PORT=1883
MQTT_USERNAME=homeassistant
MQTT_PASSWORD=la_tua_password_qui  # ← Inserisci qui la password
```

## ✅ Passo 3: Testa la Connessione

```bash
python test_mqtt_connection.py
```

Dovresti vedere: ✅ **TUTTI I TEST COMPLETATI**

## ✅ Passo 4: Avvia il Controller

```bash
python main.py
```

Il controller:
- Si connetterà a Home Assistant via MQTT
- Pubblicherà automaticamente la configurazione Discovery
- Il dispositivo apparirà in Home Assistant

## ✅ Passo 5: Verifica in Home Assistant

1. Vai su http://localhost:8123
2. **Impostazioni** → **Dispositivi e servizi**
3. Cerca **"Boiler AI Controller"** (dovrebbe apparire automaticamente)
4. Se non appare, ricarica la pagina o riavvia Home Assistant

## ✅ Passo 6: Aggiungi una Card

1. Vai sul tuo **Dashboard** (Lovelace)
2. Clicca sui **3 puntini** in alto a destra → **Modifica Dashboard**
3. Clicca **+ Aggiungi carta**
4. Seleziona **Clima**
5. Scegli l'entità: `climate.boiler_ai_controller_climate`
6. Salva

Ora puoi controllare la caldaia direttamente da Home Assistant! 🎉

## 🔧 Troubleshooting

### Il dispositivo non appare
- Verifica i log del controller: `python main.py`
- Cerca messaggi come "Sent HA Discovery Config"
- Assicurati che MQTT Discovery sia abilitato in Home Assistant

### Errore di autenticazione
- Verifica username/password nel file `.env`
- Controlla le credenziali in Home Assistant → Mosquitto broker

### Vuoi anche l'interfaccia web?
```bash
python web_server.py
```
Poi apri: http://localhost:8000
