# 🔧 Come Configurare MQTT in Home Assistant

Se non vedi "MQTT" in Home Assistant, significa che non è ancora configurato. Ecco come farlo:

## ✅ Metodo 1: Usa l'Addon Mosquitto Broker (Raccomandato)

### Passo 1: Installa Mosquitto Broker

1. **Apri Home Assistant**: http://localhost:8123
2. **Vai su**: Impostazioni → Componenti aggiuntivi
3. **Clicca su**: "Negozio componenti aggiuntivi" (in basso)
4. **Cerca**: "Mosquitto broker"
5. **Clicca su**: "Mosquitto broker"
6. **Clicca su**: "Installa"
7. **Attendi** che l'installazione finisca

### Passo 2: Avvia Mosquitto Broker

1. Dopo l'installazione, vedrai la pagina di configurazione
2. **Clicca su**: "Avvia" (in alto a destra)
3. **Verifica** che lo stato sia "In esecuzione" ✅

### Passo 3: Configura MQTT in Home Assistant

1. **Vai su**: Impostazioni → Dispositivi e servizi
2. **Clicca su**: "Aggiungi integrazione" (in basso a destra)
3. **Cerca**: "MQTT"
4. **Seleziona**: "MQTT"
5. **Configura**:
   - Broker: `localhost` (o `core-mosquitto` se è un addon)
   - Porta: `1883`
   - Username: (lascia vuoto se non configurato)
   - Password: (lascia vuoto se non configurato)
6. **Salva**

### Passo 4: Abilita MQTT Discovery

1. **Vai su**: Impostazioni → Dispositivi e servizi
2. **Cerca**: "MQTT" nella lista
3. **Clicca su**: "MQTT"
4. **Clicca su**: "Configura"
5. **Verifica** che "Abilita Discovery" sia ATTIVO ✅
6. Se non lo è, **attivalo** e **salva**

## ✅ Metodo 2: Configura MQTT Manualmente (Broker Esterno)

Se vuoi usare il broker locale (`broker.py`):

1. **Vai su**: Impostazioni → Dispositivi e servizi
2. **Clicca su**: "Aggiungi integrazione"
3. **Cerca**: "MQTT"
4. **Seleziona**: "MQTT"
5. **Configura**:
   - Broker: `localhost`
   - Porta: `1883`
   - Username: (lascia vuoto - broker locale è anonimo)
   - Password: (lascia vuoto)
6. **Salva**

## 🔍 Verifica che MQTT Funzioni

Dopo la configurazione:

1. **Vai su**: Impostazioni → Dispositivi e servizi
2. Dovresti vedere **"MQTT"** nella lista
3. **Clicca su**: "MQTT"
4. Dovresti vedere lo stato "Connesso" ✅

## 📝 Note Importanti

- Se usi Docker, il broker potrebbe essere `core-mosquitto` invece di `localhost`
- Se Mosquitto richiede autenticazione, configura username/password
- Dopo aver configurato MQTT, **riavvia Home Assistant**

## 🆘 Se Non Funziona

1. **Verifica che il broker sia in esecuzione**:
   - Se usi Mosquitto: Componenti aggiuntivi → Mosquitto broker → Verifica che sia "In esecuzione"
   - Se usi broker.py: Verifica che la finestra Python sia aperta

2. **Controlla i log di Home Assistant**:
   - Impostazioni → Sistema → Log
   - Cerca errori MQTT

3. **Riprova la configurazione**:
   - Rimuovi l'integrazione MQTT
   - Riconfigurala da zero

---

**Una volta configurato MQTT, il dispositivo "Boiler AI Controller" dovrebbe apparire automaticamente!** 🎯
