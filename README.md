# Local Boiler LLM Controller

## Introduzione

Questo software serve a controllare una caldaia domestica intelligente utilizzando un'Intelligenza Artificiale che gira localmente sul tuo computer (Ollama). L'obiettivo e ottimizzare il riscaldamento analizzando i dati in tempo reale, senza mai inviare informazioni su Internet.

Tutto il sistema e progettato per funzionare in totale privacy e sicurezza. L'IA agisce come un decisore, ma e sottoposta a regole rigide per evitare temperature troppo alte o troppo basse.

## Requisiti

Prima di iniziare, assicurati di avere:

1. Python installato sul tuo computer (versione 3.11 o successiva).
2. Il software Ollama installato e in esecuzione.
3. Un modello di IA scaricato su Ollama (consigliato: qwen3:8b).

## Installazione

Segui questi passaggi per preparare il progetto:

1. Scarica tutti i file di questo progetto in una cartella.
2. Apri il terminale (Prompt dei comandi o PowerShell) all'interno di quella cartella.
3. Installa le librerie necessarie scrivendo:
   pip install -r requirements.txt
4. Prepara la configurazione:
   - Trova il file chiamato `env.example`.
   - Fanne una copia e rinominala in `.env`.
   - Modifica il file `.env` con le tue impostazioni (vedi sezione "Come Usarlo").

## Interfaccia Web (Dashboard)

Il progetto include un'interfaccia grafica web moderna per monitorare e controllare la caldaia dal browser!

### Avviare il Server Web

Per avviare il server web, esegui:
```bash
python web_server.py
```

Poi apri il browser e vai su: **http://localhost:8000**

L'interfaccia mostra:
- 🌡️ **Temperatura corrente** in tempo reale
- 🎯 **Temperatura target** (setpoint)
- ⚙️ **Stato del sistema** (heating/idle/off)
- 📊 **Grafico** dell'andamento della temperatura
- 🎛️ **Controlli manuali** per impostare la temperatura

I dati si aggiornano automaticamente via WebSocket senza bisogno di ricaricare la pagina.

> **Nota**: Il server web deve essere avviato insieme agli altri componenti (broker, simulation, main.py) per funzionare correttamente.

## Come Usarlo (Modalita Simulazione Completa)

Se non hai una caldaia smart collegata, puoi testare il funzionamento simulando tutto sul tuo PC. Per farlo, dovrai aprire **cinque** finestre separate del terminale (quattro per il sistema + una per il web server).

### Passaggio 1: Avviare il Postino (Broker)

Nella prima finestra del terminale, scrivi:
`python broker.py`

Questo programma serve a trasportare i messaggi. Vedrai una scritta che conferma l'avvio. Non chiudere questa finestra.

### Passaggio 2: Avviare la Caldaia Finta (Simulazione)

Nella seconda finestra del terminale, scrivi:
`python simulation.py`

Questo programma finge di essere la tua caldaia. Vedrai dei messaggi che indicano la temperatura attuale.

### Passaggio 3: Avviare Home Assistant Finto (Simulazione HA)

Nella terza finestra, scrivi:
`python mock_ha.py`

Questo script simula il server domotico Home Assistant. Inviera comandi di temperatura e segnali di "vita" al sistema.

### Passaggio 4: Avviare il Cervello (Controller)

Nella quarta finestra del terminale, scrivi:
`python main.py`

Questo programmi coordinera tutto.

- **Se HA e connesso**: Seguira la temperatura richiesta da `mock_ha.py`.
- **Se HA sparisce** (chiudi la finestra 3): Dopo 2 minuti passera in **Modalita Manuale** (50°C fissi) per sicurezza.

## Come Usarlo (Modalita Reale)

### Integrazione con Home Assistant Docker

Se hai Home Assistant in esecuzione su Docker, segui questa guida dettagliata:

📖 **Vedi la guida completa**: [HA_DOCKER_SETUP.md](HA_DOCKER_SETUP.md)

#### Quick Start:

1. **Configura il file `.env`**:
   ```bash
   cp env.example .env
   ```
   
   Poi modifica `.env` con:
   ```env
   # Per Windows/Mac con Docker
   MQTT_BROKER=host.docker.internal
   MQTT_PORT=1883
   
   # Se MQTT richiede autenticazione (configurato in HA)
   MQTT_USERNAME=tuo_username
   MQTT_PASSWORD=tua_password
   ```

2. **Testa la connessione**:
   ```bash
   python test_mqtt_connection.py
   ```
   Questo script verifica che tutto sia configurato correttamente.

3. **Avvia il controller**:
   ```bash
   python main.py
   ```

4. **Verifica in Home Assistant**:
   - Vai su **Impostazioni** → **Dispositivi e servizi**
   - Dovresti vedere **"Boiler AI Controller"** apparire automaticamente
   - Aggiungi una card Lovelace per controllarlo

#### Note Importanti:

- Il sistema usa **MQTT Discovery** per auto-configurarsi in Home Assistant
- Assicurati che l'addon **Mosquitto broker** sia installato e in esecuzione in Home Assistant
- Se `host.docker.internal` non funziona, usa l'IP del container Docker o `localhost`

### Integrazione con Home Assistant Standard

Se possiedi un sistema Home Assistant standard (non Docker):

1. Modifica il file `.env` inserendo l'indirizzo IP del tuo server Home Assistant alla voce `MQTT_BROKER`.
2. Assicurati che Home Assistant abbia MQTT Discovery abilitato.
3. Avvia il programma principale:
   ```bash
   python main.py
   ```

## Analisi del Funzionamento

Ecco una spiegazione semplice di come sono divisi i file e cosa fanno:

- **main.py**: E il file principale. Ora e stato ripulito e suddiviso in funzioni chiare: controlla la connessione con Home Assistant, decide la temperatura target (seguendo HA o usando un valore di sicurezza se offline), consulta l'IA e infine esegue la decisione validata.
- **src/safety.py**: E il "freno di emergenza". Controlla ogni decisione dell'IA. Se l'IA propone una temperatura sopra i 65 gradi o sotto i 40, questo file blocca il comando per sicurezza.
- **src/llm_client.py**: E l'interprete. Prende i dati numerici della caldaia, li trasforma in una domanda per l'IA (Ollama) e decifra la risposta ricevuta.
- **src/mqtt_service.py**: E l'antenna. Si occupa di ricevere i dati dalla rete e di spedire i comandi, funzionando in sottofondo.
- **simulation.py**: Un programma utile solo per i test, che genera dati finti per vedere se tutto funziona senza rischiare di accendere davvero il riscaldamento.
- **web_server.py**: Il server web che fornisce l'interfaccia grafica. Si connette a MQTT per ricevere dati in tempo reale e li invia ai browser connessi via WebSocket.

## Note sulla Sicurezza

La sicurezza e la priorita assoluta di questo sistema. Non viene mai data piena autonomia all'IA. Esiste un controllo matematico (nel file safety.py) che impedisce fisicamente l'invio di comandi pericolosi, indipendentemente da cosa "pensa" o "dice" l'IA.
