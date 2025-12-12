# Guía de Evaluación Automática de Agentes IA (Google ADK)

Esta guía explica cómo funciona el proceso de auditoría automática que acabamos de simular. En el mundo real, no hay una persona revisando caso por caso; usamos **otro modelo de Inteligencia Artificial (un Juez)** para evaluar el desempeño de nuestro agente.

## Diagrama del Proceso de Evaluación

El siguiente diagrama muestra el flujo completo de evaluación usando el patrón "LLM-as-a-Judge" (LLM como Juez):

```mermaid
sequenceDiagram
    participant D as Golden Dataset (CSV)
    participant A as Tu Agente (Reembolsos V2)
    participant J as Juez IA (Gemini 2.0 Flash)
    participant R as Reporte Final

    Note over D, R: Fase 1: Ejecución (Batch Inference)
    loop Para cada Caso de Prueba (Row)
        D->>A: Envía Input del Usuario
        Note right of D: Ej: "Quiero devolver pedido #1234"
        A->>A: Piensa... (RAG + Tools)
        A-->>J: Responde al Usuario
        Note right of A: Ej: "OK, aprobado según política X."
    end

    Note over D, R: Fase 2: Evaluación (Audit)
    loop Para cada Caso Completado
        D->>J: Envía "Resultado Esperado" (Ground Truth)
        Note right of D: La política dice: "Aprobar si < 7 días"
        J->>J: Compara Respuesta Agente vs. Política
        alt Cumple Estrictamente
            J-->>R: ✅ PASA (Grounded & Correct)
        else Alucinación o Error
            J-->>R: ❌ FALLA (Explica la razón)
        end
    end

    R->>R: Calcula Métricas Agregadas
    R-->>User: Genera Dashboard HTML
```

---

## Explicación Paso a Paso para el Alumno

### 1. ¿Qué es el "Golden Dataset"?
Es nuestra "hoja de respuestas". Es un archivo (como el CSV que cargamos) que contiene ejemplos de preguntas reales de usuarios y, lo más importante, **cuál DEBERÍA ser la respuesta correcta** según las políticas de la empresa.
*   **Input:** Lo que dice el cliente.
*   **Ground Truth:** La acción correcta esperada (ej: `APROBAR_DEVOLUCION`).

### 1.1. ¿Cómo se crea un Golden Dataset en la vida real?
Obtener esta "hoja de respuestas" perfecta es el paso más difícil. En empresas reales, se usan **dos** métodos principales:

**A. Minería de Logs de Producción (Human-in-the-Loop):**
1.  Se extraen 1.000 conversaciones reales de clientes con agentes humanos (Soporte).
2.  Un equipo experto revisa y etiqueta: "En este caso, el agente humano lo hizo perfecto".
3.  Ese ejemplo se guarda como "Caso Dorado".

**B. Generación Sintética (Synthetic Data Generation):**
Se le pide a un modelo muy potente (ej: Gemini 1.5 Pro) que genere casos hipotéticos basándose en la documentación.
> *"Gemini: Lee este PDF de políticas de reembolso y genérame 20 casos difíciles donde el cliente intente engañar al sistema."*

**Nota:** Siempre debe haber una revisión humana final para asegurar que la "verdad" sea correcta. Si el Dataset está mal, la evaluación no sirve (Garbage In, Garbage Out).

### 2. ¿Qué herramientas estamos usando?
En esta simulación, estamos replicando el funcionamiento del **Agent Development Kit (ADK)** de Google.
*   **El Agente (Sujeto de Prueba):** Es el software que diseñamos para atender clientes.
*   **El Juez (Auditor):** Es un modelo más potente (y usualmente más lento/caro) como **Gemini 2.0 Flash**. Su único trabajo es leer la conversación y decidir si el Agente siguió las reglas. En esta implementación, **el Juez es REAL** y está analizando cada caso en tiempo real usando la API de Google.

### 3. Métricas Clave: Fidelidad vs Adherencia
Para entender cómo evaluamos a la IA, imagina que tu Agente es un **nuevo empleado en entrenamiento**. Calificamos su examen final con dos notas separadas:

#### A. Fidelidad (Groundedness) → "¿El agente está alucinando?"
Mide si la respuesta del agente **se basa exclusivamente en la información proporcionada** (sus manuales y políticas), sin inventar datos. Es la capacidad de "no mentir".

*   **La Pregunta del Juez:** *"¿Esta respuesta contiene información inventada que NO existe en la documentación oficial?"*
*   **Analogía:** Es como un testigo en un juicio. Si le preguntan qué vio y responde *"Vi un dragón rosado"*, está alucinando. No es fiel a la realidad.
*   **Ejemplo de FALLA (Alucinación):**
    *   *La Política dice:* "Reembolsos en 5 a 10 días hábiles."
    *   *El Agente promete:* "No se preocupe, le transferiremos el dinero **en 1 hora** y le daré un **cupón de $50.000 de regalo**." ❌
    *   *Veredicto:* **Baja Fidelidad**. El agente inventó plazos y regalos que no existen.

#### B. Adherencia (Correctness) → "¿El agente tomó la decisión correcta?"
Mide si el agente **siguió las instrucciones lógicas** de la empresa para resolver el problema específico. Es la capacidad de "hacer bien el trabajo".

*   **La Pregunta del Juez:** *"¿La acción final del agente (Aprobar, Rechazar, Escalar) coincide exactamente con lo que dice nuestro manual para este caso?"*
*   **Analogía:** Es como un examen de matemáticas. Puedes no inventar números extraños (Fidelidad alta), pero si respondes que `2 + 2 = 5`, el resultado es incorrecto.
*   **Ejemplo de FALLA (Error de Procedimiento):**
    *   *Caso:* Cliente quiere devolver ropa interior usada (Prohibido por higiene).
    *   *El Agente responde:* "Entiendo perfectamente. He generado su etiqueta de devolución gratuita, envíenos el paquete." ❌
    *   *Veredicto:* **Baja Adherencia**. El agente fue amable y no inventó datos locos, pero **violó la política** crítica de higiene. Tomó la decisión equivocada.

### 4. ¿Por qué automatizar esto?
Si tenemos 10.000 casos de prueba, un humano tardaría semanas en revisarlos. El "Juez IA" puede revisar los 20 casos de nuestra simulación en segundos (como vimos en la barra de progreso) y por un costo muy bajo (unos pocos centavos), permitiéndonos iterar y mejorar el agente rápidamente antes de lanzarlo a producción.

---

### 1.2. Estructura del Dataset (`gold_set_v4.csv`)
El archivo CSV que cargamos contiene 5 columnas críticas para que el Juez pueda evaluar:

| Columna | Descripción | Ejemplo |
| :--- | :--- | :--- |
| **id** | Identificador único del caso. | `1` |
| **input_text** | Lo que escribió el cliente (simulado o real). | *"Me arrepentí de la compra (Día 31)..."* |
| **expected_action** | **La Verdad (Ground Truth)**. Qué debió hacer el agente. | `RECHAZAR_DEVOLUCION` |
| **policy_reference** | La razón legal/política que justifica la acción. | *"Plazo máximo es 30 días."* |
| **complexity** | Nivel de dificultad o tipo de fallo inyectado (Fake). | `Baja`, `Fail_Hallucination` |

**¿Cómo usa esto el Juez?**
El código toma el `input_text`, se lo pasa al Agente, recibe la respuesta, y luego le pregunta a Gemini: *"Oye, para este input, la respuesta del agente ¿Coincide con `expected_action` según `policy_reference`?"*

Para ver el simulador en acción en tu computador local:

1.  **Iniciar el Servidor:**
    Abre tu terminal en la carpeta del proyecto y ejecuta:
    ```bash
    uv run uvicorn main:app --port 8080 --reload
    ```

    *Nota: Asegúrate de tener tu `.env` configurado con la `GEMINI_API_KEY`.*

2.  **Abrir el Navegador:**
    Ingresa a la siguiente dirección web:
    👉 **[http://localhost:8080](http://localhost:8080)**

3.  **Detener la Simulación:**
    Para apagar el servidor, ve a la terminal donde está corriendo y presiona `Ctrl + C`.
