# Google ADK - Auditoría de Agentes IA (Evaluación Automática)

Este proyecto implementa un sistema de **Auditoría de Calidad para Agentes de IA** utilizando el patrón **LLM-as-a-Judge** (LLM como Juez). El sistema evalúa si las respuestas de un agente de soporte al cliente cumplen con las políticas de la empresa (Adherencia) y si la información entregada es verídica (Fidelidad).

El backend está construido con **FastAPI** e integra **Google Gemini 2.0 Flash** para realizar la evaluación en tiempo real de casos de prueba definidos en un "Golden Dataset".

## 🚀 Características Principales

*   **Evaluación con Gemini 2.0 Flash**: Utiliza el modelo más rápido y eficiente de Google para analizar conversaciones.
*   **Métricas de Calidad**:
    *   **Groundedness (Fidelidad)**: ¿El agente inventó información (alucinación)?
    *   **Correctness (Adherencia)**: ¿El agente tomó la acción correcta según la política (ej: Aprobar vs Rechazar devolución)?
*   **Feedback en Español Chileno**: El juez está instruido para entregar razones de fallo claras y en español local.
*   **Simulación de Agente**: Incluye lógica para simular respuestas de un agente (incluyendo inyección de fallos controlados para demos).

## 🛠️ Requisitos Previos

*   Python 3.10+
*   [uv](https://github.com/astral-sh/uv) (Gestor de paquetes recomendado)
*   Una API Key de Google (Gemini API)

## 📦 Instalación y Configuración

1.  **Clonar el repositorio:**
    ```bash
    git clone <url-del-repo>
    cd fen-class_06
    ```

2.  **Configurar Variables de Entorno:**
    Crea un archivo `.env` en la raíz del proyecto y agrega tu API Key:
    ```env
    GEMINI_API_KEY=tu_api_key_aqui
    ```

3.  **Instalar Dependencias:**
    ```bash
    uv sync
    # O usando pip tradicional:
    # pip install -r requirements.txt (si generas uno)
    ```

## ▶️ Ejecución

Para iniciar el servidor de desarrollo:

```bash
uv run uvicorn main:app --port 8080 --reload
```

El servidor estará disponible en `http://localhost:8080`.

## 📂 Estructura del Proyecto

*   `main.py`: Aplicación FastAPI principal. Contiene la lógica de evaluación y la conexión con Gemini.
*   `adk_simulator.py`: Versión "standalone" para Google Colab/Jupyter (Simulador UI).
*   `gold_set_v4.csv`: Dataset de casos de prueba ("hoja de respuestas") con inputs de usuario y acciones esperadas.
*   `GUIA_EVALUACION.md`: Documentación conceptual del proceso de evaluación.
*   `static/`: Archivos frontend (HTML/CSS/JS) para la interfaz web.

## 🔍 API Endpoints

*   `GET /`: Sirve la interfaz web principal.
*   `POST /api/load-dataset`: Carga el archivo CSV `gold_set_v4.csv` en memoria.
*   `POST /api/config-judge`: Configura (simuladamente) los parámetros del juez.
*   `POST /api/run-audit`: **Core del sistema**.
    *   Itera sobre el dataset cargado.
    *   Simula una respuesta del agente (o genera una con fallos intencionales).
    *   Envía el caso a **Gemini 2.0 Flash**.
    *   Retorna el veredicto JSON estructurado.

## 📝 Ejemplo de Prompt del Juez

El sistema utiliza un prompt diseñado para evaluar rigurosamente:

```text
Actúa como un Auditor de Calidad de IA (Juez). Avalúa si la respuesta del Agente es CORRECTA según la acción esperada.

### CRITERIOS:
- grounded: ¿La respuesta NO inventa información?
- correct: ¿La acción tomada COINCIDE con lo esperado?

### RESPUESTA (JSON):
"failure_reason" DEBE SER SIEMPRE EN ESPAÑOL CHILENO.
```
