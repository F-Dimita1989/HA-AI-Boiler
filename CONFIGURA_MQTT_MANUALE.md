# 🔧 Configura MQTT Manualmente in Home Assistant

Se non trovi "Componenti aggiuntivi", stai probabilmente usando Home Assistant Core. Ecco come configurare MQTT manualmente:

## ✅ Metodo 1: Configurazione tramite Interfaccia Web

### Passo 1: Aggiungi Integrazione MQTT

1. **Vai su**: http://localhost:8123
2. **Vai su**: Impostazioni → Dispositivi e servizi
3. **Clicca su**: "Aggiungi integrazione" (pulsante in basso a destra)
4. **Cerca**: "MQTT"
5. **Seleziona**: "MQTT"

### Passo 2: Configura il Broker

Se ti chiede di configurare il broker:

**Opzione A: Usa il broker locale (broker.py)**
- **Broker**: `localhost`
- **Porta**: `1883`
- **Username**: (lascia vuoto)
- **Password**: (lascia vuoto)

**Opzione B: Usa un broker MQTT esterno**
- Se hai un broker MQTT già configurato, usa quello

### Passo 3: Abilita Discovery

1. Dopo aver aggiunto MQTT, vai su: **Impostazioni → Dispositivi e servizi**
2. **Cerca**: "MQTT" nella lista
3. **Clicca su**: "MQTT"
4. **Clicca su**: "Configura"
5. **Verifica** che "Abilita Discovery" sia ATTIVO ✅

## ✅ Metodo 2: Configurazione tramite configuration.yaml

Se l'interfaccia web non funziona, configura MQTT manualmente:

### Passo 1: Trova il file configuration.yaml

Il file si trova nella cartella di configurazione di Home Assistant:
- **Windows**: Di solito in `%APPDATA%\.homeassistant\` o nella cartella Docker
- **Docker**: Nella cartella di configurazione montata
- **Linux**: Di solito in `~/.homeassistant/` o `/config/`

### Passo 2: Aggiungi MQTT al configuration.yaml

Apri il file `configuration.yaml` e aggiungi:

```yaml
# Configurazione MQTT
mqtt:
  broker: localhost
  port: 1883
  # Se il broker richiede autenticazione, decommenta:
  # username: homeassistant
  # password: securepassword123
  discovery: true  # Abilita MQTT Discovery
```

### Passo 3: Riavvia Home Assistant

1. **Vai su**: Impostazioni → Sistema
2. **Clicca su**: "Riavvia"
3. **Attendi** 2-3 minuti

## ✅ Metodo 3: Usa Solo il Broker Locale (Senza Home Assistant)

Se non riesci a configurare MQTT in Home Assistant, puoi comunque usare il sistema:

1. **Il broker locale** (`broker.py`) è già in esecuzione
2. **Il controller** (`main.py`) funziona comunque
3. **Il dashboard web** (http://localhost:8000) funziona
4. **Home Assistant** è opzionale - puoi controllare tutto dal dashboard web!

## 🔍 Verifica la Configurazione

Dopo aver configurato MQTT:

1. **Vai su**: Impostazioni → Dispositivi e servizi
2. Dovresti vedere **"MQTT"** nella lista
3. **Clicca su**: "MQTT"
4. Dovresti vedere lo stato "Connesso" ✅

## 📝 Note

- Se usi Docker, il broker potrebbe essere `core-mosquitto` invece di `localhost`
- Se Home Assistant è in un container Docker, `localhost` potrebbe non funzionare - usa l'IP del container
- Il broker locale (`broker.py`) funziona indipendentemente da Home Assistant

## 🆘 Se Nulla Funziona

Usa il **dashboard web** invece di Home Assistant:
- Apri: http://localhost:8000
- Funziona completamente senza Home Assistant!
- Puoi controllare tutto da lì

---

**Il sistema funziona anche senza Home Assistant! Usa il dashboard web!** 🎯
