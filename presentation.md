---
marp: true
theme: default
paginate: true
size: 16:9
backgroundColor: #ffffff
color: #202124
style: |
  @import url('https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@400;600;700&family=Nunito+Sans:wght@300;400;600;700&display=swap');
  
  section {
    font-family: 'Nunito Sans', sans-serif;
    padding: 60px;
  }
  
  ul, ol, li { text-align: left; }
  
  h1, h2, h3 {
    font-family: 'Josefin Sans', sans-serif;
    color: #0b57d0; /* Google Blue */
  }
  
  h1 { font-size: 60px; }
  h2 { font-size: 40px; }
  
  a { color: #0b57d0; text-decoration: none; }
  div.columns { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; }
  
  /* Ensure mermaid fits and centers */
  .mermaid { display: flex; justify-content: center; align-items: center; height: 100%; }
  .mermaid svg { max-height: 600px; max-width: 100%; }
  
  strong { color: #0b57d0; }
  blockquote { background: #e8f0fe; border-left: 10px solid #0b57d0; color: #202124; padding: 1em; border-radius: 8px; }
---

<!-- class: lead -->

# Evaluación Automática de Agentes IA
## Google ADK & "LLM-as-a-Judge"

---

# ¿Por qué evaluar Agentes?

> "No basta con revisar el resultado final. Debemos evaluar la **trayectoria** y el uso de herramientas."

### Reto: Los Agentes son Probabilísticos 🎲
A diferencia del software tradicional, un agente puede responder diferente cada vez.
*   **Trayectoria:** ¿Pensó correctamente?
*   **Respuesta:** ¿Es segura y útil?

---


# El Proceso: "LLM-as-a-Judge" 👨‍⚖️

<div class="columns">

<div>

### Fase 1: Ejecución 🏃
El Agente intenta resolver casos del **Golden Dataset** (nuestra "hoja de respuestas").

</div>

<div>

### Fase 2: Auditoría 🔍
Un **Juez IA** (ej. Gemini 2.0 Flash) compara:
1.  La respuesta del Agente
2.  La política oficial
3.  El resultado esperado

</div>

</div>

---


<div class="mermaid" style="text-align: center;">
%%{init: {'theme': 'base', 'themeVariables': { 'signalColor': '#000000', 'signalTextColor': '#000000', 'actorLineColor': '#000000', 'loopLineColor': '#000000'}}}%%
sequenceDiagram
    participant D as Dataset
    participant A as Agente
    participant J as Juez IA
    participant R as Reporte

    Note over D, R: Fase 1: Ejecución
    loop Para cada Caso
        D->>A: Envía Input
        A->>A: Piensa...
        A-->>J: Responde
    end

    Note over D, R: Fase 2: Evaluación
    loop Para cada Caso
        D->>J: Envía "Ground Truth"
        J->>J: Compara vs. Política
        alt Cumple
            J-->>R: ✅ PASA
        else Alucinación
            J-->>R: ❌ FALLA
        end
    end

    R->>R: Calcula Métricas
    R-->>D: Genera Dashboard
</div>

---

# Conceptos Clave 🗝️

### 1. Golden Dataset
La verdad absoluta.
*   **Input:** Queja del cliente.
*   **Ground Truth:** Acción esperada (`ESCALAR`).

### 2. Métricas del ADK
1.  **🛡️ Fidelidad (Groundedness):** ¿Invento datos? (Alucinaciones)
2.  **✅ Adherencia (Correctness):** ¿Siguió el procedimiento?

---


# Beneficios 🚀

<div class="columns">

<div>

## Velocidad ⚡
Evaluar 20 casos toma segundos.
*Iteración rápida.*

</div>

<div>

## Costo 💸
Centavos vs. Horas humanas.
*Escalabilidad.*

</div>

</div>

> "Fail fast, fix faster."

---

# Resumen de Herramientas 🛠️

*   **Agente:** El software ("Reembolsos V2")
*   **Juez:** Auditor imparcial (Gemini)
*   **ADK Eval:** Orquestador CLI
*   **Dashboard:** Visualización final
