# 🏠 Guida Completa: Integrazione Home Assistant

Questa guida ti aiuta a configurare Home Assistant per funzionare con il Boiler AI Controller.

## ✅ Prerequisiti

- ✅ Broker MQTT in esecuzione (`python broker.py`)
- ✅ Controller in esecuzione (`python main.py`)
- ✅ Home Assistant accessibile su http://localhost:8123

## 📋 Passo 1: Configura MQTT in Home Assistant

### 1.1 Aggiungi l'Integrazione MQTT

1. **Apri Home Assistant**: http://localhost:8123
2. **Vai su**: Impostazioni → Dispositivi e servizi
3. **Clicca su**: "Aggiungi integrazione" (pulsante grande in basso a destra)
4. **Cerca**: "MQTT"
5. **Seleziona**: "MQTT"

### 1.2 Configura il Broker

**IMPORTANTE**: La configurazione dipende da come è installato Home Assistant!

#### Se Home Assistant è in DOCKER:

```
┌─────────────────────────────────────┐
│ Broker: host.docker.internal        │
│ Porta: 1883                         │
│ Username: (LASCIA VUOTO)            │
│ Password: (LASCIA VUOTO)            │
└─────────────────────────────────────┘
```

#### Se Home Assistant è LOCALE (non Docker):

```
┌─────────────────────────────────────┐
│ Broker: localhost o 127.0.0.1       │
│ Porta: 1883                         │
│ Username: (LASCIA VUOTO)            │
│ Password: (LASCIA VUOTO)            │
└─────────────────────────────────────┘
```

**⚠️ CRUCIALE**: Lascia **VUOTI** username e password! Il broker locale è anonimo.

### 1.3 Salva la Configurazione

1. Clicca su "Invia" o "Salva"
2. Se vedi un errore, controlla i log (vedi sotto)

## 📋 Passo 2: Abilita MQTT Discovery

1. **Vai su**: Impostazioni → Dispositivi e servizi
2. **Cerca**: "MQTT" nella lista delle integrazioni
3. **Clicca su**: "MQTT"
4. **Clicca su**: "Configura"
5. **Verifica** che "Abilita Discovery" sia **ATTIVO** ✅
6. Se non lo è, **ATTIVALO** e **salva**

## 📋 Passo 3: Pubblica il Discovery Config

Esegui questo script per pubblicare il Discovery config:

```bash
python risolvi_ha_mqtt.py
```

Questo script:
- Verifica che il broker funzioni
- Pubblica il Discovery config 5 volte
- Fornisce istruzioni dettagliate

## 📋 Passo 4: Riavvia Home Assistant

1. **Vai su**: Impostazioni → Sistema
2. **Clicca su**: "Riavvia"
3. **Attendi** 2-3 minuti che Home Assistant si riavvii

## 📋 Passo 5: Verifica il Dispositivo

1. **Vai su**: Impostazioni → Dispositivi e servizi
2. **Cerca**: "Boiler AI Controller" o "Local Boiler AI"
3. Se non appare:
   - Attendi 60 secondi
   - Ricarica la pagina (F5)
   - Controlla i log (vedi sotto)

## 🔍 Troubleshooting

### Errore: "Impossibile connettersi"

**Possibili cause:**

1. **Home Assistant è in Docker e usa `localhost`**
   - **Soluzione**: Usa `host.docker.internal` invece di `localhost`

2. **Username/Password inseriti**
   - **Soluzione**: Lasciali VUOTI - il broker è anonimo

3. **Broker non in esecuzione**
   - **Soluzione**: Avvia `python broker.py`

4. **Porta sbagliata**
   - **Soluzione**: Usa `1883`

### Verifica la Connessione

1. **Controlla i log di Home Assistant**:
   - Impostazioni → Sistema → Log
   - Cerca errori MQTT
   - Dovresti vedere il motivo della connessione fallita

2. **Testa il broker**:
   ```bash
   python test_mqtt_connection.py
   ```
   Se funziona, il problema è nella configurazione di Home Assistant.

3. **Verifica lo stato MQTT**:
   - Impostazioni → Dispositivi e servizi → MQTT
   - Dovresti vedere "Connesso" ✅

### Il Dispositivo Non Appare

1. **Verifica MQTT Discovery**:
   - Deve essere abilitato
   - Impostazioni → Dispositivi e servizi → MQTT → Configura

2. **Ripubblica il Discovery**:
   ```bash
   python risolvi_ha_mqtt.py
   ```

3. **Riavvia Home Assistant**:
   - Impostazioni → Sistema → Riavvia

4. **Attendi e ricarica**:
   - Home Assistant impiega 30-60 secondi per rilevare nuovi dispositivi
   - Ricarica la pagina dopo aver atteso

## 🎯 Aggiungi una Card Lovelace

Una volta che il dispositivo appare:

1. **Vai sul Dashboard** (Lovelace)
2. **Clicca sui 3 puntini** in alto a destra → **Modifica Dashboard**
3. **Clicca**: "+ Aggiungi carta"
4. **Seleziona**: "Clima"
5. **Scegli**: `climate.boiler_ai_controller_climate`
6. **Salva**

Ora puoi controllare la caldaia direttamente da Home Assistant! 🎉

## 📊 Funzionalità Disponibili

Una volta configurato, in Home Assistant puoi:

- ✅ **Vedere la temperatura corrente**
- ✅ **Impostare la temperatura target**
- ✅ **Cambiare la modalità** (heat/off)
- ✅ **Vedere lo stato del sistema**
- ✅ **Creare automazioni** basate sulla temperatura
- ✅ **Integrare con altri dispositivi**

## 🔄 Mantenimento

- Il broker MQTT deve essere **sempre in esecuzione**
- Se riavvii il controller, il Discovery viene ripubblicato automaticamente
- Se modifichi la configurazione, riavvia Home Assistant

---

**Seguendo questa guida, Home Assistant dovrebbe funzionare perfettamente!** 🎯
