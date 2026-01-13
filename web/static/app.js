// WebSocket connection
let ws = null;
let chart = null;
let temperatureHistory = [];
const MAX_HISTORY = 50;

// Initialize WebSocket connection
function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    
    ws = new WebSocket(wsUrl);
    
    ws.onopen = () => {
        console.log('WebSocket connected');
        updateConnectionStatus(true);
    };
    
    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            updateDashboard(data);
        } catch (e) {
            console.error('Error parsing WebSocket message:', e);
        }
    };
    
    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        updateConnectionStatus(false);
    };
    
    ws.onclose = () => {
        console.log('WebSocket disconnected');
        updateConnectionStatus(false);
        // Reconnect after 3 seconds
        setTimeout(connectWebSocket, 3000);
    };
}

// Update connection status indicator
function updateConnectionStatus(connected) {
    const statusDot = document.querySelector('.status-dot');
    const statusText = document.getElementById('statusText');
    
    if (connected) {
        statusDot.className = 'status-dot connected';
        statusText.textContent = 'Connesso';
    } else {
        statusDot.className = 'status-dot disconnected';
        statusText.textContent = 'Disconnesso';
    }
}

// Update dashboard with new data
function updateDashboard(data) {
    // Update current temperature
    if (data.temperature !== null && data.temperature !== undefined) {
        const currentTempEl = document.getElementById('currentTemp').querySelector('.temp-value');
        currentTempEl.textContent = data.temperature.toFixed(1);
        
        // Update status
        const tempStatusEl = document.getElementById('tempStatus');
        if (data.temperature < 45) {
            tempStatusEl.textContent = 'Freddo';
            tempStatusEl.style.color = '#3b82f6';
        } else if (data.temperature < 55) {
            tempStatusEl.textContent = 'Tiepido';
            tempStatusEl.style.color = '#f59e0b';
        } else {
            tempStatusEl.textContent = 'Caldo';
            tempStatusEl.style.color = '#ef4444';
        }
        
        // Add to history
        temperatureHistory.push({
            time: new Date(),
            temp: data.temperature
        });
        
        if (temperatureHistory.length > MAX_HISTORY) {
            temperatureHistory.shift();
        }
        
        updateChart();
    }
    
    // Update target temperature
    if (data.setpoint !== null && data.setpoint !== undefined) {
        const targetTempEl = document.getElementById('targetTemp').querySelector('.temp-value');
        targetTempEl.textContent = data.setpoint.toFixed(1);
        
        // Update slider
        const slider = document.getElementById('tempSlider');
        slider.value = data.setpoint;
        document.getElementById('sliderValue').textContent = `${data.setpoint.toFixed(1)}°C`;
        
        // Update temperature difference
        if (data.temperature !== null && data.temperature !== undefined) {
            const diff = data.temperature - data.setpoint;
            const diffEl = document.getElementById('tempDiff');
            diffEl.textContent = `${diff > 0 ? '+' : ''}${diff.toFixed(1)}°C`;
            diffEl.className = diff > 0 ? 'temp-diff positive' : 'temp-diff negative';
        }
    }
    
    // Update boiler status
    if (data.status) {
        const statusEl = document.getElementById('boilerStatus');
        statusEl.textContent = data.status;
        statusEl.className = 'status-badge ' + data.status.toLowerCase();
    }
    
    // Update system mode
    if (data.mode) {
        document.getElementById('systemMode').textContent = `Mode: ${data.mode}`;
    }
    
    // Update last update time
    if (data.last_update) {
        const lastUpdate = new Date(data.last_update);
        const now = new Date();
        const diffSeconds = Math.floor((now - lastUpdate) / 1000);
        
        let timeText;
        if (diffSeconds < 60) {
            timeText = `${diffSeconds}s fa`;
        } else if (diffSeconds < 3600) {
            timeText = `${Math.floor(diffSeconds / 60)}m fa`;
        } else {
            timeText = lastUpdate.toLocaleTimeString('it-IT');
        }
        
        document.getElementById('lastUpdate').textContent = `Ultimo aggiornamento: ${timeText}`;
    }
}

// Initialize temperature chart
function initChart() {
    const ctx = document.getElementById('tempChart').getContext('2d');
    
    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Temperatura (°C)',
                data: [],
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 3,
                pointHoverRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        color: '#cbd5e1'
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    ticks: {
                        color: '#cbd5e1'
                    },
                    grid: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    }
                },
                x: {
                    ticks: {
                        color: '#cbd5e1'
                    },
                    grid: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    }
                }
            }
        }
    });
}

// Update chart with new data
function updateChart() {
    if (!chart) return;
    
    const labels = temperatureHistory.map(d => 
        d.time.toLocaleTimeString('it-IT', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
    );
    const data = temperatureHistory.map(d => d.temp);
    
    chart.data.labels = labels;
    chart.data.datasets[0].data = data;
    chart.update('none'); // 'none' for smooth animation
}

// Setup temperature slider
function setupControls() {
    const slider = document.getElementById('tempSlider');
    const sliderValue = document.getElementById('sliderValue');
    const setTempBtn = document.getElementById('setTempBtn');
    const controlMessage = document.getElementById('controlMessage');
    
    slider.addEventListener('input', (e) => {
        const value = parseFloat(e.target.value);
        sliderValue.textContent = `${value.toFixed(1)}°C`;
    });
    
    setTempBtn.addEventListener('click', () => {
        const temp = parseFloat(slider.value);
        
        if (ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({
                action: 'set_temperature',
                value: temp
            }));
            
            controlMessage.textContent = `Temperatura impostata a ${temp.toFixed(1)}°C`;
            controlMessage.className = 'message success';
            
            setTimeout(() => {
                controlMessage.textContent = '';
                controlMessage.className = 'message';
            }, 3000);
        } else {
            controlMessage.textContent = 'Errore: WebSocket non connesso';
            controlMessage.className = 'message error';
        }
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initChart();
    setupControls();
    connectWebSocket();
    
    // Fetch initial status
    fetch('/api/status')
        .then(res => res.json())
        .then(data => updateDashboard(data))
        .catch(err => console.error('Error fetching initial status:', err));
});
