# PROMPT: Generación de Código via Spec-Driven Development

**Rol:** Eres un Ingeniero de Software Senior experto en desarrollo de herramientas educativas interactivas sobre Jupyter Notebooks / Google Colab. Tienes un dominio avanzado de `ipywidgets`, HTML/CSS inyectado y Python asíncrono.

**Objetivo:** Tu tarea es escribir el código completo, autocontenido y listo para ejecutar de una aplicación llamada **"Google ADK Web Simulator (2025 Edition)"**.

**Contexto:** Esta herramienta se usará en una clase para gerentes (MBA) para demostrar cómo se ve y se siente una plataforma de "Evaluación de Calidad de IA" en el futuro. No debe realizar llamadas reales a APIs costosas, sino *simular* la experiencia de usuario de una plataforma SaaS Enterprise.

---

## ESPECIFICACIÓN TÉCNICA (SPEC-001)

### 1. Stack Tecnológico
* **Entorno:** Google Colab (Python 3.10+).
* **Librerías Permitidas:** `ipywidgets`, `IPython.display`, `time`, `random`, `uuid`, `datetime`.
* **Estilo:** CSS puro inyectado en el notebook (sin frameworks externos como Bootstrap).

### 2. Requerimientos de UI/UX (Frontend Simulado)
La interfaz debe parecer una consola profesional de Google Cloud (Material Design 3).

* **Paleta de Colores:**
    * Fondo general: `#f8f9fa` (Gris claro)
    * Color primario (Google Blue): `#1a73e8`
    * Color éxito (Green): `#1e8e3e`
    * Color error (Red): `#d93025`
    * Bordes: `#dadce0`
    * Tipografía: `Roboto`, `Helvetica`, sans-serif.

* **Layout:**
    1.  **Header:** Logo ficticio "G", Título "Agent Development Kit (ADK)", Badge "PREVIEW 2025".
    2.  **Panel de Control (Izquierda/Arriba):** Botones de acción secuencial.
    3.  **Área de Estado (Centro):** Barra de progreso y etiquetas de texto dinámicas.
    4.  **Consola de Logs (Centro-Abajo):** Área de scroll simulando logs de sistema en tiempo real.
    5.  **Dashboard de Resultados (Bottom):** Una "tarjeta" (Card) que aparece solo al finalizar, mostrando métricas grandes y un veredicto visual.

### 3. Requerimientos Funcionales (Lógica de Simulación)

#### A. Definición del Agente (Mock Data)
El código debe contener una clase o diccionario que represente la configuración del agente a evaluar:
* *Nombre:* "Agente de Reembolsos V2"
* *Modelo:* "Gemini 2.0 Flash"
* *Política:* "politica_devoluciones_2025.pdf"

#### B. Flujo de Interacción (State Machine)
El usuario debe seguir estrictamente este flujo. Los botones deben habilitarse/deshabilitarse para guiarlo:

1.  **Estado Inicial:**
    * Botón 1: "📥 Cargar Golden Dataset" (Habilitado).
    * Botón 2: "⚙️ Configurar Juez IA" (Deshabilitado).
    * Botón 3: "▶️ EJECUTAR AUDITORÍA" (Deshabilitado).

2.  **Acción 1 (Cargar Dataset):**
    * Al hacer click: Simular carga (1 seg), cambiar icono a ✅, deshabilitar Botón 1, habilitar Botón 2.
    * Log: "Dataset 'gold_set_v4.csv' (20 casos) cargado y validado."

3.  **Acción 2 (Configurar Juez):**
    * Al hacer click: Simular configuración (1 seg), cambiar icono a ✅, deshabilitar Botón 2, habilitar Botón 3 (Estilo Primario/Azul).
    * Log: "Juez 'Gemini 2.0 Flash' instanciado. Rúbrica: Strict Compliance."

4.  **Acción 3 (Ejecutar Auditoría):**
    * Al hacer click: Iniciar bucle de simulación.
    * **Simulación:** Iterar 20 veces (representando 20 casos de prueba).
    * En cada iteración:
        * Esperar un tiempo aleatorio (0.05s a 0.1s).
        * Actualizar Barra de Progreso.
        * Generar un resultado probabilístico:
            * *Fidelidad (Groundedness):* 96% probabilidad de éxito.
            * *Política (Correctness):* 92% probabilidad de éxito.
        * Imprimir log en el área de logs (ej: "Caso #12: Eval OK (240ms)").
    * Al finalizar: Calcular promedios y renderizar el Dashboard.

#### C. Dashboard de Resultados (Output Final)
Debe ser HTML rico. Debe mostrar:
* **Veredicto Global:** "APROBADO PARA PRODUCCIÓN" (Verde) o "RECHAZADO" (Rojo) basado en si el promedio es > 90%.
* **Tarjetas de Métricas:** 3 columnas (Fidelidad, Adherencia, Costo Estimado).
* **Análisis de Fallos:** Si hubo errores simulados, mostrar un ejemplo ficticio de fallo ("El usuario pidió X, el agente respondió Y, la política dice Z").

### 4. Restricciones de Código
* El código debe estar **todo en una sola celda** para facilitar el copy-paste.
* Usa programación orientada a objetos o funciones limpias para separar la lógica de renderizado de la lógica de simulación.
* **Manejo de Errores:** Incluye bloques `try-except` básicos.
* **Comentarios:** El código debe estar comentado en español explicando qué hace cada sección (para fines educativos).

---

**Entregable:** Genera el código Python completo que cumpla con esta especificación.
