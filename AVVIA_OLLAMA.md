# 🚀 Come Avviare Ollama

## ✅ Ollama è Installato!

Ollama è già installato sul tuo sistema. Ecco come avviarlo:

## Metodo 1: Avvio Automatico (Raccomandato)

Ollama dovrebbe avviarsi automaticamente all'avvio di Windows. Se non è in esecuzione:

### Avvio Manuale

1. **Cerca "Ollama" nel menu Start** di Windows
2. Clicca su **Ollama** per avviarlo
3. Oppure esegui nel terminale:
   ```bash
   ollama serve
   ```

## Metodo 2: Da Terminale

Apri PowerShell o CMD e esegui:

```bash
ollama serve
```

Questo avvierà il server Ollama su `http://localhost:11434`

## Verifica che Funzioni

Dopo l'avvio, verifica che Ollama risponda:

```bash
ollama list
```

Oppure apri nel browser: http://localhost:11434

## Scarica il Modello Necessario

Il controller usa il modello `qwen3:8b`. Per scaricarlo:

```bash
ollama pull qwen3:8b
```

**Nota**: Il download può richiedere diversi minuti (circa 4-5 GB)

## Modelli Alternativi

Se `qwen3:8b` è troppo grande, puoi usare modelli più piccoli:

```bash
# Modello più piccolo (circa 2 GB)
ollama pull qwen2.5:3b

# Oppure altri modelli
ollama pull llama3.2:3b
ollama pull phi3:mini
```

Poi modifica il file `.env`:
```env
LLM_MODEL=qwen2.5:3b  # o il modello che preferisci
```

## Verifica Modelli Installati

Per vedere tutti i modelli disponibili:

```bash
ollama list
```

## Avvio Automatico con Windows

Per far avviare Ollama automaticamente all'avvio:

1. Premi `Win + R`
2. Digita `shell:startup` e premi Invio
3. Crea un file `.bat` con:
   ```batch
   @echo off
   start "" "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" serve
   ```
4. Salva come `avvia_ollama.bat`

## Troubleshooting

### Ollama non si avvia

1. Verifica che sia installato:
   ```bash
   where ollama
   ```

2. Riavvia il servizio:
   ```bash
   taskkill /F /IM ollama.exe
   ollama serve
   ```

### Porta 11434 già in uso

Se la porta è occupata:
```bash
# Trova il processo che usa la porta
netstat -ano | findstr :11434

# Termina il processo (sostituisci PID con il numero trovato)
taskkill /PID <PID> /F
```

### Modello non trovato

Se il modello non viene trovato:
```bash
# Verifica i modelli disponibili
ollama list

# Scarica il modello
ollama pull qwen3:8b
```

## Test Rapido

Per testare che Ollama funzioni:

```bash
ollama run qwen3:8b "Ciao, funzioni?"
```

Se risponde, tutto è configurato correttamente! ✅

---

**Una volta avviato Ollama, il controller Boiler AI potrà usare l'AI per prendere decisioni intelligenti!** 🤖
