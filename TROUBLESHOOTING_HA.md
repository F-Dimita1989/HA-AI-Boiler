# 🔧 Troubleshooting - Home Assistant Discovery

Se il dispositivo "Boiler AI Controller" non appare in Home Assistant, segui questi passaggi:

## ✅ Passo 1: Verifica MQTT Discovery

1. **Apri Home Assistant**: http://localhost:8123
2. **Vai su**: Impostazioni → Dispositivi e servizi
3. **Clicca su "MQTT"** → **"Configura"**
4. **Verifica che "Abilita Discovery" sia ATTIVO** ✅
5. Se non lo è, **attivalo e salva**

## ✅ Passo 2: Forza la Pubblicazione Discovery

Esegui lo script di fix:

```bash
python fix_ha_discovery.py
```

Questo script:
- Pubblica il Discovery config su MQTT
- Pubblica lo stato iniziale
- Verifica la connessione

## ✅ Passo 3: Ricarica Home Assistant

Dopo aver eseguito lo script:

1. **Ricarica la pagina** di Home Assistant (F5)
2. Oppure **riavvia Home Assistant**:
   - Impostazioni → Sistema → Riavvia

## ✅ Passo 4: Verifica i Topic MQTT

Il Discovery config viene pubblicato su:
```
homeassistant/climate/boiler_ai_controller/config
```

Per verificare che sia pubblicato:

1. **Installa MQTT Explorer** (opzionale ma utile)
2. Connettiti al broker `localhost:1883`
3. Cerca il topic sopra
4. Dovresti vedere il payload JSON

## ✅ Passo 5: Verifica i Log del Controller

Controlla la finestra Python del controller. Dovresti vedere:

```
Connected to MQTT Broker!
Sent HA Discovery Config to homeassistant/climate/boiler_ai_controller/config
```

Se non vedi questi messaggi, il controller potrebbe non essere connesso.

## ✅ Passo 6: Riavvia il Controller

Se necessario, riavvia il controller:

1. Chiudi la finestra Python del controller
2. Riavvia: `python main.py`
3. Verifica i log per errori

## ✅ Passo 7: Verifica Configurazione MQTT

Assicurati che il file `.env` sia corretto:

```env
MQTT_BROKER=localhost
MQTT_PORT=1883
MQTT_USERNAME=homeassistant
MQTT_PASSWORD=securepassword123
```

## 🔍 Problemi Comuni

### Il dispositivo non appare dopo il Discovery

**Soluzione**: 
- Attendi 30-60 secondi dopo la pubblicazione
- Ricarica la pagina Home Assistant
- Riavvia Home Assistant se necessario

### MQTT Discovery è disabilitato

**Soluzione**:
- Vai su Impostazioni → Dispositivi e servizi → MQTT → Configura
- Attiva "Abilita Discovery"
- Salva e ricarica

### Errore di connessione MQTT

**Soluzione**:
```bash
python test_mqtt_connection.py
```

Verifica che:
- Il broker MQTT sia in esecuzione
- Le credenziali siano corrette
- La porta 1883 sia accessibile

### Il Discovery config non viene pubblicato

**Soluzione**:
```bash
python fix_ha_discovery.py
```

Questo script forza la pubblicazione del Discovery config.

## 📝 Note Importanti

- Il Discovery config viene pubblicato **solo quando il controller si connette**
- Se riavvii il controller, il Discovery viene ripubblicato automaticamente
- Home Assistant potrebbe impiegare 30-60 secondi per rilevare nuovi dispositivi
- Se modifichi il Discovery config, devi eliminare il vecchio (pubblica un payload vuoto) prima di pubblicare il nuovo

## 🆘 Se Nulla Funziona

1. **Verifica che il broker MQTT sia in esecuzione** in Home Assistant
2. **Controlla i log di Home Assistant**:
   - Impostazioni → Sistema → Log
   - Cerca errori MQTT o Discovery
3. **Prova a riavviare tutto**:
   - Riavvia Home Assistant
   - Riavvia il controller
   - Esegui `python fix_ha_discovery.py`

---

**Dopo aver seguito questi passaggi, il dispositivo dovrebbe apparire in Home Assistant!** 🎉
