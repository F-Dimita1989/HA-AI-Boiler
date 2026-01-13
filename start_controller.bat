@echo off
echo ========================================
echo  BOILER AI CONTROLLER - Avvio Sistema
echo ========================================
echo.

echo [1/2] Verificando connessione MQTT...
python test_mqtt_connection.py
if %errorlevel% neq 0 (
    echo.
    echo ❌ Test MQTT fallito! Verifica la configurazione.
    pause
    exit /b 1
)

echo.
echo [2/2] Avviando il controller...
echo.
echo Il controller si connetterà a Home Assistant.
echo Apri http://localhost:8123 per vedere il dispositivo.
echo.
echo Premi CTRL+C per fermare il controller.
echo.

python main.py

pause
