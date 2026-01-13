# 🔧 Risolvi "Impossibile Connettersi" a MQTT in Home Assistant

## ✅ Il Broker Funziona!

Il test mostra che il broker MQTT funziona correttamente. Il problema è nella configurazione di Home Assistant.

## 🔍 Possibili Cause

### 1. Home Assistant è in Docker e "localhost" non funziona

Se Home Assistant gira in Docker, `localhost` si riferisce al container, non alla macchina host.

**Soluzione:**
- Usa `host.docker.internal` invece di `localhost` (Windows/Mac)
- Oppure usa l'IP della macchina host
- Oppure usa `172.17.0.1` (IP del gateway Docker)

### 2. Problema di Autenticazione

Il broker locale (`broker.py`) è **anonimo** (non richiede username/password), ma Home Assistant potrebbe cercare di autenticarsi.

**Soluzione:**
- In Home Assistant, quando configuri MQTT, **lascia vuoti** username e password
- Se c'è un campo "Autenticazione", seleziona "Nessuna" o "Anonimo"

### 3. Porta Bloccata o Diversa

**Soluzione:**
- Verifica che la porta sia `1883`
- Se usi Docker, verifica che la porta sia mappata correttamente

## ✅ Soluzioni Passo-Passo

### Soluzione 1: Configurazione Corretta in Home Assistant

1. **Vai su**: Impostazioni → Dispositivi e servizi → Aggiungi integrazione
2. **Cerca**: "MQTT"
3. **Configura**:
   - **Broker**: 
     - Se HA è su Docker: `host.docker.internal` o `172.17.0.1`
     - Se HA è locale: `localhost` o `127.0.0.1`
   - **Porta**: `1883`
   - **Username**: (LASCIA VUOTO - il broker locale è anonimo)
   - **Password**: (LASCIA VUOTO)
4. **Salva**

### Soluzione 2: Usa il Broker di Home Assistant (Mosquitto)

Se il broker locale non funziona con Home Assistant:

1. **Installa Mosquitto in Home Assistant**:
   - Se hai "Componenti aggiuntivi": Installa "Mosquitto broker"
   - Se non ce l'hai: Usa il broker locale e configura HA come sopra

2. **Configura il controller per usare il broker di HA**:
   - Modifica il file `.env`:
   ```env
   MQTT_BROKER=localhost  # o l'IP del container HA
   MQTT_PORT=1883
   MQTT_USERNAME=homeassistant  # se richiesto
   MQTT_PASSWORD=securepassword123  # se richiesto
   ```

### Soluzione 3: Verifica la Configurazione

1. **Controlla i log di Home Assistant**:
   - Impostazioni → Sistema → Log
   - Cerca errori MQTT
   - Dovresti vedere il motivo della connessione fallita

2. **Testa la connessione dal controller**:
   ```bash
   python test_mqtt_connection.py
   ```
   Se funziona, il problema è nella configurazione di Home Assistant.

## 🎯 Configurazione Rapida

### Per Home Assistant in Docker:

**Broker**: `host.docker.internal`  
**Porta**: `1883`  
**Username**: (vuoto)  
**Password**: (vuoto)

### Per Home Assistant Locale:

**Broker**: `localhost` o `127.0.0.1`  
**Porta**: `1883`  
**Username**: (vuoto)  
**Password**: (vuoto)

## 📝 Note Importanti

- Il broker locale (`broker.py`) è **anonimo** - non richiede autenticazione
- Se Home Assistant chiede username/password, **lasciali vuoti**
- Se sei in Docker, `localhost` non funziona - usa `host.docker.internal`

## 🆘 Se Ancora Non Funziona

1. **Verifica che il broker sia in esecuzione**:
   ```bash
   python test_mqtt_connection.py
   ```

2. **Riavvia Home Assistant** dopo aver configurato MQTT

3. **Usa il dashboard web** invece:
   - http://localhost:8000
   - Funziona completamente senza Home Assistant!

---

**Il broker funziona! Il problema è solo nella configurazione di Home Assistant.** 🎯
