```mermaid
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
````
