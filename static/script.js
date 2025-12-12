document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const btnLoad = document.getElementById('btn-load');
    const btnConfig = document.getElementById('btn-config');
    const btnRun = document.getElementById('btn-run');
    
    const progressContainer = document.querySelector('.progress-container');
    const progressBar = document.getElementById('audit-progress');
    const logConsole = document.getElementById('log-console');
    const dashboardArea = document.getElementById('dashboard-area');

    // Helper: Add Log
    function addLog(message, type = 'info', detail = null) {
        const entry = document.createElement('div');
        const timestamp = new Date().toLocaleTimeString([], { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' }) + '.' + Math.floor(Math.random() * 999);
        
        let cssClass = 'log-info';
        let icon = 'ℹ️';

        if (type === 'success') { cssClass = 'log-success'; icon = '✅'; }
        if (type === 'warning') { cssClass = 'log-warning'; icon = '⚠️'; }
        if (type === 'error') { cssClass = 'log-error'; icon = '❌'; }
        if (type === 'command') { cssClass = 'log-command'; icon = '$'; }
        
        // Truncate very long messages for the main line
        let displayMsg = message;
        if (message.length > 80) displayMsg = message.substring(0, 80) + '...';

        entry.className = `log-entry ${cssClass}`;
        
        let html = `<span class="log-timestamp">[${timestamp}]</span> <span>${icon} ${displayMsg}</span>`;
        if (detail) {
            html += `<div style="margin-left:90px; color:#aaa; font-size:11px;">${detail}</div>`
        }
        
        entry.innerHTML = html;
        
        logConsole.appendChild(entry);
        logConsole.scrollTop = logConsole.scrollHeight;
    }

    // Step 1: Load Dataset
    btnLoad.addEventListener('click', async () => {
        btnLoad.disabled = true;
        btnLoad.textContent = '⏳ Cargando...';
        addLog("Iniciando carga de dataset: 'gold_set_v4.csv'...");

        try {
            const res = await fetch('/api/load-dataset', { method: 'POST' });
            const data = await res.json();
            
            addLog(data.message, 'success');
            addLog("Vista previa: [Baja] Devolución por daño, [Media] Rechazar fuera de plazo...", 'info');
            btnLoad.textContent = '✅ Dataset Cargado';
            btnLoad.classList.add('btn-success-state');
            
            btnConfig.disabled = false;
        } catch (e) {
            addLog("Error de conexión", 'error');
        }
    });

    // Step 2: Config Judge
    btnConfig.addEventListener('click', async () => {
        btnConfig.disabled = true;
        btnConfig.textContent = '⏳ Configurando...';
        addLog("Inicializando Juez IA (Modelo: Gemini Ultra Reasoner)...");

        try {
            const res = await fetch('/api/config-judge', { method: 'POST' });
            const data = await res.json();
            
            addLog(data.message, 'success');
            if(data.command) addLog(data.command, 'command');
            
            btnConfig.textContent = '✅ Juez Listo';
            btnConfig.classList.add('btn-success-state');
            
            btnRun.disabled = false;
            btnRun.classList.add('md-btn-primary');
        } catch (e) {
            addLog("Error de conexión", 'error');
        }
    });

    // Step 3: Run Audit
    btnRun.addEventListener('click', async () => {
        btnRun.disabled = true;
        btnRun.textContent = '⏳ Auditando...';
        progressContainer.style.display = 'block';
        addLog("INICIANDO AUDITORÍA AUTOMATIZADA...", 'warning');

        try {
            const res = await fetch('/api/run-audit', { method: 'POST' });
            const data = await res.json();
            
            const total = data.results.length;
            
            const revealLogs = async () => {
                for (const r of data.results) {
                    await new Promise(resolve => setTimeout(resolve, 50)); // Fast playback
                    
                    const status = (r.grounded && r.correct) ? "OK" : "FAIL";
                    const type = status === "OK" ? 'success' : 'error';
                    
                    // Specific failure logging
                    let detail = null;
                    if (status === "FAIL" && r.failure_reason) {
                        detail = `Reason: ${r.failure_reason}`;
                        addLog(`Caso #${r.id}: ${status} - ${r.summary}`, type, detail);
                    } else if (r.id % 5 === 0) {
                        // Log only every 5th success to reduce noise, but ALWAYS log failures
                        addLog(`Caso #${r.id}: ${status} - ${r.summary}`, 'info');
                    }
                    
                    progressBar.value = ((r.id) / total) * 100;
                }
                
                finishAudit(data);
            };
            
            revealLogs();
            
        } catch (e) {
            addLog("Error en auditoría", 'error');
        }
    });

    function finishAudit(data) {
        btnRun.textContent = '✅ Auditoría Finalizada';
        addLog("Auditoría completada. Generando reporte...", 'warning');
        
        setTimeout(() => {
            renderDashboard(data);
        }, 800);
    }

    function renderDashboard(data) {
        const scores = data.scores;
        const verdictClassBackend = data.final_verdict.includes("APROBADO") ? 'verdict-pass' : 'verdict-fail';
        
        // Find specific failures for the report
        const failures = data.results.filter(r => !r.grounded || !r.correct);
        let failureHtml = "";
        
        if (failures.length > 0) {
            failureHtml = failures.slice(0, 10).map(f => 
                `<li style="margin-bottom: 12px; padding: 10px; background-color: #fdf2f2; border-radius: 6px; border-left: 4px solid #d93025; list-style: none;">
                    <div style="font-weight: 600; color: #d93025; font-size: 14px;">⚠️ Caso #${f.id}: ${f.failure_reason}</div>
                    <div style="margin-top: 4px; font-size: 13px; color: #333;"><strong>Pregunta Usuario:</strong> "${f.summary}"</div>
                </li>`
            ).join("");
        } else {
            failureHtml = "<li style='list-style:none;'>Ninguna falla crítica detectada.</li>";
        }

        dashboardArea.innerHTML = `
        <div class="dashboard-card">
            <div class="verdict-header">
                <h3>RESULTADO FINAL DE LA EVALUACIÓN</h3>
                <span class="verdict-badge ${verdictClassBackend}">${data.final_verdict}</span>
            </div>
            
            <div class="metrics-grid">
                <div class="metric-item">
                    <strong>${scores.groundedness}%</strong>
                    <span>Fidelidad (Groundedness)</span>
                    <div style="font-size:10px; color:#aaa;">Target: >95%</div>
                </div>
                <div class="metric-item">
                    <strong>${scores.correctness}%</strong>
                    <span>Adherencia a Política</span>
                    <div style="font-size:10px; color:#aaa;">Target: >90%</div>
                </div>

                <div class="metric-item">
                    <strong>USD ${scores.cost_est.toFixed(4)}</strong>
                    <span>Costo Real</span>
                    <div style="font-size:10px; color:#aaa; margin-top:4px;">${data.methodology.cost_formula}</div>
                </div>
            </div>

            <!-- Methodology Explanation Box -->
            <div style="background-color: #e8f0fe; border-radius: 8px; padding: 12px; margin-top: 20px; border: 1px solid #d2e3fc;">
                <h5 style="margin: 0 0 8px 0; color: #1967d2; font-size: 13px;">🤖 Metodología de Evaluación (LLM-as-a-Judge)</h5>
                <p style="font-size: 12px; color: #404040; margin: 0; line-height: 1.4;">
                    <strong>Cómo funciona:</strong> Cada caso de prueba es analizado por un segundo LLM (Juez) que compara la respuesta del agente contra la política oficial.
                    <br>
                    <strong>Criterio:</strong> Se utiliza una rúbrica de <em>${data.methodology.rubric}</em> para determinar Pasa/Falla de forma binaria.
                </p>
            </div>
            
            <div style="margin-top: 24px;">
                <h4 style="margin: 0 0 12px 0; color: #5f6368;">⏱️ Distribución de Latencia del Juez</h4>
                <div style="height: 200px; width: 100%;">
                    <canvas id="latencyChart"></canvas>
                </div>
            </div>

            <div style="margin-top: 24px; padding-top: 16px; border-top: 1px solid #eee;">
                <h4 style="margin: 0 0 12px 0; color: #d93025;">⚠️ Análisis de Fallas Detectadas</h4>
                <ul style="padding-left: 0; margin: 0;">
                    ${failureHtml}
                </ul>
            </div>
            
            <div style="text-align:center; margin-top:20px;">
                 <button onclick="location.reload()" class="md-btn">🔄 Reiniciar Demo</button>
            </div>
        </div>
        `;
        dashboardArea.style.display = 'block';

        // Render Chart
        renderChart(data.results.map(r => r.judge_latency_ms));
    }

    function renderChart(latencies) {
        const ctx = document.getElementById('latencyChart').getContext('2d');
        
        // Simple binning
        const bins = [0, 500, 1000, 1500, 2000, 3000, 5000];
        const counts = new Array(bins.length - 1).fill(0);
        
        latencies.forEach(lat => {
            for (let i = 0; i < bins.length - 1; i++) {
                if (lat >= bins[i] && lat < bins[i+1]) {
                    counts[i]++;
                    break;
                }
            }
        });

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['<0.5s', '0.5-1s', '1-1.5s', '1.5-2s', '2-3s', '>3s'],
                datasets: [{
                    label: 'Casos por Rango de Tiempo (ms)',
                    data: counts,
                    backgroundColor: 'rgba(26, 115, 232, 0.6)',
                    borderColor: 'rgba(26, 115, 232, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: { beginAtZero: true, ticks: { stepSize: 1 } },
                    x: { grid: { display: false } }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }

});
