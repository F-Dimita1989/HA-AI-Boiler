# 📊 Sensori Home Assistant

## ✅ Sensori Aggiunti

Il sistema ora pubblica **4 sensori** su Home Assistant oltre all'entità Climate:

### 1. **Boiler Temperature** 🌡️
- **Nome**: `Boiler Temperature`
- **Topic**: `boiler_ai_controller/status/current_temp`
- **Tipo**: Sensor (Temperature)
- **Unità**: °C
- **Descrizione**: Temperatura corrente della caldaia
- **Aggiornamento**: Ogni 5 secondi (quando la simulazione pubblica)

### 2. **Boiler Target Temperature** 🎯
- **Nome**: `Boiler Target Temperature`
- **Topic**: `boiler_ai_controller/status/target_temp`
- **Tipo**: Sensor (Temperature)
- **Unità**: °C
- **Descrizione**: Temperatura target impostata
- **Aggiornamento**: Quando viene impostato un nuovo setpoint

### 3. **Boiler Status** ⚙️
- **Nome**: `Boiler Status`
- **Topic**: `boiler/status`
- **Tipo**: Sensor
- **Icona**: `mdi:radiator`
- **Descrizione**: Stato della caldaia (heating/idle)
- **Valori**: `heating`, `idle`
- **Aggiornamento**: Quando cambia lo stato

### 4. **Boiler Mode** 🔥
- **Nome**: `Boiler Mode`
- **Topic**: `boiler_ai_controller/status/mode`
- **Tipo**: Sensor
- **Icona**: `mdi:thermostat`
- **Descrizione**: Modalità del controller (heat/off)
- **Valori**: `heat`, `off`
- **Aggiornamento**: Quando cambia la modalità

## 🏠 Entità in Home Assistant

Quando il dispositivo viene scoperto, vedrai:

**Dispositivo: Local Boiler AI**
- **Climate**: Boiler AI Controller (controllo temperatura)
- **Sensor**: Boiler Temperature
- **Sensor**: Boiler Target Temperature
- **Sensor**: Boiler Status
- **Sensor**: Boiler Mode

## 📍 Dove Trovare i Sensori

1. **Vai su Home Assistant**
2. **Settings → Devices & Services**
3. **Cerca "Local Boiler AI"**
4. **Clicca sul dispositivo**
5. **Vedrai tutte le entità elencate**

## 🔄 Aggiornamento Automatico

I sensori si aggiornano automaticamente quando:
- La simulazione pubblica nuovi dati (ogni 5 secondi)
- Il controller riceve comandi da Home Assistant
- Lo stato della caldaia cambia

## 🛠️ Come Forzare la Pubblicazione

Se i sensori non appaiono in Home Assistant:

```bash
python forza_aggiornamento_ha.py
```

Poi in Home Assistant:
1. Settings → Devices & Services → MQTT
2. Clicca su "Configure" o "Reload"
3. Oppure riavvia Home Assistant

## 📊 Utilizzo dei Sensori

Puoi usare i sensori per:
- **Dashboard**: Aggiungi card per visualizzare temperatura e stato
- **Automazioni**: Crea automazioni basate sulla temperatura
- **Grafici**: Visualizza l'andamento della temperatura nel tempo
- **Notifiche**: Avvisi quando la temperatura supera soglie

### Esempio Dashboard Card

```yaml
type: entities
title: Boiler Status
entities:
  - entity: climate.boiler_ai_controller
  - entity: sensor.boiler_temperature
  - entity: sensor.boiler_target_temperature
  - entity: sensor.boiler_status
  - entity: sensor.boiler_mode
```

### Esempio Automazione

```yaml
alias: Alert High Temperature
trigger:
  - platform: numeric_state
    entity_id: sensor.boiler_temperature
    above: 62
action:
  - service: notify.mobile_app
    data:
      message: "Temperatura caldaia alta: {{ states('sensor.boiler_temperature') }}°C"
```

## 🔍 Verifica Funzionamento

Per verificare che i sensori funzionino:

```bash
python verifica_ha_pubblicazione.py
```

Dovresti vedere messaggi su tutti i topic dei sensori.

## 📝 Note Tecniche

- I sensori usano **MQTT Discovery** per la configurazione automatica
- I topic sono configurati in `src/config.py`
- La pubblicazione avviene in `src/mqtt_service.py`
- Tutti i sensori condividono lo stesso dispositivo per organizzazione
