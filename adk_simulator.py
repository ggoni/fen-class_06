# Google ADK Web Simulator (2025 Edition)
# Generated via Spec-Driven Development
# Target Environment: Google Colab / Jupyter Notebook

import ipywidgets as widgets
from IPython.display import display, HTML, clear_output
import asyncio
import time
import random
import datetime
import uuid

# --- PHASE 1: UI STYLING & FOUNDATION ---
STYLE_SHEET = """
<style>
/* Material Design 3 Variables */
:root {
    --md-sys-color-primary: #1a73e8;
    --md-sys-color-on-primary: #ffffff;
    --md-sys-color-background: #f8f9fa;
    --md-sys-color-surface: #ffffff;
    --md-sys-color-outline: #dadce0;
    --md-sys-color-success: #1e8e3e;
    --md-sys-color-error: #d93025;
    --md-sys-typescale-body-large-font: 'Roboto', 'Helvetica', sans-serif;
}

.adk-container {
    font-family: var(--md-sys-typescale-body-large-font);
    background-color: var(--md-sys-color-background);
    padding: 24px;
    border-radius: 12px;
    border: 1px solid var(--md-sys-color-outline);
    max-width: 900px;
    margin: 0 auto;
    box-shadow: 0 4px 6px rgba(0,0,0,0.05);
}

.adk-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
    padding-bottom: 16px;
    border-bottom: 1px solid var(--md-sys-color-outline);
}

.adk-logo-area {
    display: flex;
    align-items: center;
    gap: 12px;
}

.google-g {
    font-size: 28px;
    font-weight: bold;
    color: var(--md-sys-color-primary); /* Simplified G logo */
}

.adk-title {
    font-size: 20px;
    font-weight: 500;
    color: #202124;
}

.adk-badge {
    background-color: #e8f0fe;
    color: var(--md-sys-color-primary);
    padding: 4px 12px;
    border-radius: 16px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 0.5px;
}

/* Control Panel Layout */
.control-panel {
    display: flex;
    gap: 16px;
    margin-bottom: 20px;
}

/* Status Area */
.status-area {
    background-color: var(--md-sys-color-surface);
    padding: 16px;
    border-radius: 8px;
    border: 1px solid var(--md-sys-color-outline);
    margin-bottom: 20px;
}

.status-label {
    font-size: 14px;
    color: #5f6368;
    margin-bottom: 8px;
    display: block;
}

/* Log Console */
.log-console-container {
    background-color: #202124; /* Dark console style */
    color: #e8eaed;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 13px;
    padding: 16px;
    border-radius: 8px;
    height: 250px;
    overflow-y: auto;
    border: 1px solid #3c4043;
}

.log-entry {
    margin-bottom: 4px;
    border-bottom: 1px solid #3c4043;
    padding-bottom: 2px;
}

.log-timestamp {
    color: #9aa0a6;
    margin-right: 8px;
}

.log-info { color: #8ab4f8; }
.log-success { color: #81c995; }
.log-warning { color: #fdd663; }
.log-error { color: #f28b82; }

/* Dashboard Card */
.dashboard-card {
    background: white;
    border: 1px solid var(--md-sys-color-outline);
    border-radius: 12px;
    padding: 24px;
    margin-top: 24px;
    animation: fadeIn 0.8s ease-out;
}

.verdict-header {
    text-align: center;
    margin-bottom: 24px;
}

.verdict-badge {
    display: inline-block;
    padding: 8px 24px;
    border-radius: 24px;
    font-size: 18px;
    font-weight: bold;
    color: white;
}

.verdict-pass { background-color: var(--md-sys-color-success); }
.verdict-fail { background-color: var(--md-sys-color-error); }

.metrics-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    text-align: center;
}

.metric-item strong {
    display: block;
    font-size: 24px;
    color: #202124;
}

.metric-item span {
    font-size: 12px;
    color: #5f6368;
    text-transform: uppercase;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>
"""

# --- PHASE 2 & 3: STATE & MOCK DATA ---

class AppState:
    INITIAL = "INITIAL"
    DATA_LOADED = "DATA_LOADED"
    JUDGE_CONFIGURED = "JUDGE_CONFIGURED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"

    def __init__(self):
        self.current = self.INITIAL
        self.metrics = []

class AgentConfig:
    NAME = "Agente de Reembolsos V2"
    MODEL = "Gemini 2.0 Pro"
    POLICY_DOC = "politica_devoluciones_2025.pdf"

class DatasetConfig:
    FILENAME = "gold_set_v4.csv"
    CASE_COUNT = 20

# --- PHASE 1-5: MAIN APPLICATION CLASS ---

class GoogleADKSimulator:
    def __init__(self):
        self.state = AppState()
        self.out_logs = widgets.Output(layout={'height': '250px', 'overflow_y': 'scroll'})
        self.out_dashboard = widgets.Output()
        
        # Initialize UI Components
        self._init_widgets()
        
    def _render_header(self):
        return f"""
        <div class="adk-header">
            <div class="adk-logo-area">
                <span class="google-g">G</span>
                <span class="adk-title">Agent Development Kit (ADK)</span>
            </div>
            <span class="adk-badge">PREVIEW 2025</span>
        </div>
        """

    def _init_widgets(self):
        # Buttons
        self.btn_load = widgets.Button(
            description="📥 Cargar Golden Dataset",
            layout=widgets.Layout(width='200px', height='40px'),
            style={'button_color': 'white', 'font_weight': 'bold'}
        )
        self.btn_config = widgets.Button(
            description="⚙️ Configurar Juez IA",
            disabled=True,
            layout=widgets.Layout(width='200px', height='40px')
        )
        self.btn_run = widgets.Button(
            description="▶️ EJECUTAR AUDITORÍA",
            disabled=True,
            layout=widgets.Layout(width='200px', height='40px'),
        )
        
        # Progress Bar
        self.progress = widgets.FloatProgress(
            value=0.0,
            min=0.0,
            max=100.0,
            description='Progreso:',
            bar_style='info',
            layout=widgets.Layout(width='100%', visibility='hidden')
        )
        
        # Event Bindings
        self.btn_load.on_click(self._on_load_click)
        self.btn_config.on_click(self._on_config_click)
        self.btn_run.on_click(self._on_run_click)

    def _log(self, message, type="info"):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
        icon = "ℹ️"
        css_class = "log-info"
        
        if type == "success": 
            icon = "✅"
            css_class = "log-success"
        elif type == "warning": 
            icon = "⚠️"
            css_class = "log-warning"
        elif type == "error": 
            icon = "❌"
            css_class = "log-error"

        html_log = f"""
        <div class="log-entry {css_class}">
            <span class="log-timestamp">[{timestamp}]</span>
            <span style="font-weight:500;">{icon} {message}</span>
        </div>
        """
        if "Running command" in message: # Special highlight for command simulation
             html_log = f"""
            <div class="log-entry log-info" style="border-left: 3px solid #1a73e8; padding-left: 8px;">
                <span class="log-timestamp">[{timestamp}]</span>
                <span style="font-family: monospace; color: #fff;">$ {message}</span>
            </div>
            """

        with self.out_logs:
            display(HTML(html_log))

    # --- ACTION HANDLERS ---

    def _on_load_click(self, b):
        self.btn_load.disabled = True
        self.btn_load.description = "⏳ Cargando..."
        self._log(f"Iniciando carga de dataset: '{DatasetConfig.FILENAME}'...")
        
        # Async simulation bridge pattern for ipywidgets
        asyncio.create_task(self._simulate_load())

    async def _simulate_load(self):
        await asyncio.sleep(1.0)
        
        self.state.current = AppState.DATA_LOADED
        self._log(f"Dataset '{DatasetConfig.FILENAME}' ({DatasetConfig.CASE_COUNT} casos) cargado y validado.", "success")
        
        self.btn_load.description = "✅ Dataset Cargado"
        self.btn_config.disabled = False
        self.btn_config.style.button_color = 'white' # Visual cue enabled

    def _on_config_click(self, b):
        self.btn_config.disabled = True
        self.btn_config.description = "⏳ Configurando..."
        self._log("Inicializando Juez IA (Modelo: Gemini Ultra Reasoner)...")
        
        asyncio.create_task(self._simulate_config())

    async def _simulate_config(self):
        await asyncio.sleep(1.0)
        
        self.state.current = AppState.JUDGE_CONFIGURED
        self._log("Juez instanciado. Rúbrica: 'Strict Compliance Mode' activada.", "success")
        self._log("Running command: adk web --port 8080 --agent 'Reembolsos V2' --mode audit", "info")
        
        self.btn_config.description = "✅ Juez Listo"
        self.btn_run.disabled = False
        self.btn_run.style.button_color = '#1a73e8' # Primary Blue
        self.btn_run.style.text_color = 'white'
        self.btn_run.style.font_weight = 'bold'

    def _on_run_click(self, b):
        self.btn_run.disabled = True
        self.btn_run.description = "⏳ Auditando..."
        self.progress.layout.visibility = 'visible'
        self._log("INICIANDO AUDITORÍA AUTOMATIZADA...", "warning")
        
        asyncio.create_task(self._run_audit_loop())

    async def _run_audit_loop(self):
        self.state.current = AppState.RUNNING
        results = []
        
        for i in range(1, DatasetConfig.CASE_COUNT + 1):
            # Simular latencia variable
            latency = random.uniform(0.05, 0.15)
            await asyncio.sleep(latency)
            
            # Probabilística
            is_grounded = random.random() < 0.96
            is_correct = random.random() < 0.92
            
            result = {
                "id": i,
                "grounded": is_grounded,
                "correct": is_correct,
                "latency_ms": int(latency * 1000)
            }
            results.append(result)
            
            # Update Log & Progress
            self.progress.value = (i / DatasetConfig.CASE_COUNT) * 100
            
            status = "OK" if (is_grounded and is_correct) else "FAIL"
            log_type = "success" if status == "OK" else "error"
            self._log(f"Caso #{i}: Grounded={is_grounded}, Correct={is_correct} -> {status} ({result['latency_ms']}ms)", log_type)
            
            # Auto-scroll hack for widget output
            # (In Colab, typically handles itself, but sometimes needs a JS push, skipping for simplicity)

        self.state.metrics = results
        self.state.current = AppState.COMPLETED
        self.btn_run.description = "✅ Auditoría Finalizada"
        
        self._log("Auditoría completada. Generando reporte...", "warning")
        await asyncio.sleep(0.5)
        self._render_dashboard(results)

    def _render_dashboard(self, results):
        total = len(results)
        grounded_count = sum(1 for r in results if r["grounded"])
        correct_count = sum(1 for r in results if r["correct"])
        
        score_grounded = (grounded_count / total) * 100
        score_correct = (correct_count / total) * 100
        avg_score = (score_grounded + score_correct) / 2
        
        is_passed = avg_score > 90.0
        verdict_text = "APROBADO PARA PRODUCCIÓN" if is_passed else "RECHAZADO (Requiere Revisión)"
        verdict_class = "verdict-pass" if is_passed else "verdict-fail"
        
        # Calculate fictional cost
        cost_est = total * 0.002 # $0.002 per run
        
        dashboard_html = f"""
        <div class="dashboard-card">
            <div class="verdict-header">
                <h3>RESULTADO FINAL DE LA EVALUACIÓN</h3>
                <span class="verdict-badge {verdict_class}">{verdict_text}</span>
            </div>
            
            <div class="metrics-grid">
                <div class="metric-item">
                    <strong>{score_grounded:.1f}%</strong>
                    <span>Fidelidad (Groundedness)</span>
                </div>
                <div class="metric-item">
                    <strong>{score_correct:.1f}%</strong>
                    <span>Adherencia a Política</span>
                </div>
                <div class="metric-item">
                    <strong>USD {cost_est:.3f}</strong>
                    <span>Costo Estimado</span>
                </div>
            </div>
            
            <div style="margin-top: 24px; padding-top: 16px; border-top: 1px solid #eee;">
                <h4 style="margin: 0 0 8px 0; color: #5f6368;">Análisis de Fallos (Sample)</h4>
                <p style="font-size: 13px; color: #3c4043; font-style: italic;">
                    { "Ningún fallo crítico detectado." if is_passed else 
                      "⚠️ Detectada alucinación en Caso #14: El agente inventó una cláusula de reembolso no existente en el PDF." }
                </p>
            </div>
        </div>
        """
        
        with self.out_dashboard:
            display(HTML(dashboard_html))

    def run(self):
        # 1. Render Styles
        display(HTML(STYLE_SHEET))
        
        # 2. Render Main Layout
        header_html = self._render_header()
        
        # Widget Layout
        control_panel = widgets.HBox([self.btn_load, self.btn_config, self.btn_run], layout=widgets.Layout(margin='0 0 20px 0'))
        
        # Container HTML wrapper is tricky with widgets, so we use display order
        display(HTML(f"""
        <div class="adk-container">
            {header_html}
            <div class="status-area">
                <span class="status-label">Consola de Operaciones</span>
        """))
        
        display(control_panel)
        display(self.progress)
        
        display(HTML("""
            </div>
            <div class="log-console-container">
        """))
        
        display(self.out_logs)
        
        display(HTML("""
            </div>
        """))
        
        display(self.out_dashboard)
        
        display(HTML("</div>"))
        
        self._log("Sistema ADK inicializado. Esperando entrada de usuario...")

# --- EJECUCIÓN ---
app = GoogleADKSimulator()
app.run()
