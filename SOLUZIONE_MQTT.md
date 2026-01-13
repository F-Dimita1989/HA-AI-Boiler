# 🔧 Soluzione: Broker MQTT Non Raggiungibile

## ❌ Problema
Errore: "Impossibile stabilire la connessione. Rifiuto persistente del computer di destinazione"

Questo significa che il **broker MQTT non è in esecuzione**.

## ✅ Soluzione

### Opzione 1: Usa il Broker MQTT di Home Assistant (Raccomandato)

1. **Apri Home Assistant**: http://localhost:8123
2. **Vai su**: Impostazioni → Componenti aggiuntivi → Negozio componenti aggiuntivi
3. **Cerca**: "Mosquitto broker"
4. **Installa** l'addon se non è già installato
5. **Avvialo** e verifica che sia "In esecuzione"
6. **Configura** username/password se necessario

### Opzione 2: Usa il Broker Locale (Per Test)

Se vuoi usare il broker locale incluso nel progetto:

```bash
python broker.py
```

Poi modifica il file `.env` per usare il broker locale:
```env
MQTT_BROKER=localhost
MQTT_PORT=1883
MQTT_USERNAME=
MQTT_PASSWORD=
```

## 🔍 Verifica

Dopo aver avviato il broker, testa la connessione:

```bash
python test_mqtt_connection.py
```

Dovresti vedere: ✅ **Connessione MQTT riuscita!**

## 📝 Note

- Il broker MQTT deve essere **sempre in esecuzione** per il controller
- Se usi Home Assistant, il broker Mosquitto deve essere attivo
- Se usi il broker locale, devi avviarlo prima del controller
