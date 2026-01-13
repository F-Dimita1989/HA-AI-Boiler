@echo off
echo ========================================
echo  BOILER AI CONTROLLER - Sistema Completo
echo ========================================
echo.
echo Questo script avvia TUTTO il sistema:
echo  1. Broker MQTT locale
echo  2. Simulazione caldaia
echo  3. Mock Home Assistant
echo  4. Controller principale
echo  5. Server web (dashboard)
echo.
echo Apri 5 finestre separate per ogni componente.
echo.
pause

echo.
echo [1/5] Avviando Broker MQTT...
start "MQTT Broker" cmd /k "python broker.py"

timeout /t 3 /nobreak >nul

echo [2/5] Avviando Simulazione Caldaia...
start "Boiler Simulation" cmd /k "python simulation.py"

timeout /t 2 /nobreak >nul

echo [3/5] Avviando Mock Home Assistant...
start "Mock HA" cmd /k "python mock_ha.py"

timeout /t 2 /nobreak >nul

echo [4/5] Avviando Controller...
start "Boiler Controller" cmd /k "python main.py"

timeout /t 2 /nobreak >nul

echo [5/5] Avviando Web Server...
start "Web Dashboard" cmd /k "python web_server.py"

echo.
echo ✅ Tutti i componenti sono stati avviati!
echo.
echo Dashboard Web: http://localhost:8000
echo Home Assistant: http://localhost:8123
echo.
echo Chiudi tutte le finestre per fermare il sistema.
echo.
pause
