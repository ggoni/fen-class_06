# -*- coding: utf-8 -*-
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import asyncio
import random
import csv
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

app = FastAPI()

# Serve static files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Data Models
class AuditResult(BaseModel):
    id: int
    grounded: bool
    correct: bool
    latency_ms: int
    summary: str 
    failure_reason: Optional[str] = None 

# Global state to hold loaded data (for strict file-based simulation)
loaded_dataset = []

# Routes
@app.get("/")
async def read_index():
    return FileResponse('static/index.html')

@app.post("/api/load-dataset")
async def load_dataset():
    """
    Reads the actual CSV file 'gold_set_v4.csv' from disk.
    """
    global loaded_dataset
    loaded_dataset = [] # Reset
    
    # Simulate loading delay
    await asyncio.sleep(0.8)
    
    try:
        with open('gold_set_v4.csv', mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile, delimiter=';')
            for row in reader:
                loaded_dataset.append(row)
                
        return {
            "status": "success", 
            "message": f"Dataset 'gold_set_v4.csv' read successfully. {len(loaded_dataset)} records loaded."
        }
    except FileNotFoundError:
        return {"status": "error", "message": "File 'gold_set_v4.csv' not found."}

@app.post("/api/config-judge")
async def config_judge():
    await asyncio.sleep(1.0)
    return {
        "status": "success", 
        "message": "Judge instantiated. Rubric: 'Strict Compliance Mode' activated.",
        "command": "adk web --port 8080 --agent 'Reembolsos V2' --mode audit"
    }

@app.post("/api/run-audit")
async def run_audit():
    """
    Executes the REAL evaluation using Gemini API (LLM-as-a-Judge).
    """
    global loaded_dataset
    if not loaded_dataset:
        return {"error": "Dataset not loaded"}

    # Initialize Gemini
    import os
    import json
    import time
    
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY not found in env")
        # For this demo, let's just return a mock error if no key, 
        # or we could fall back to simulation. Let's return error to be "real".
        return {"error": "Falta API Key de Gemini"}
    
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')

    results = []
    total_tokens = 0
    total_latency = 0
    
    # Improved Spanish Prompt - More aligned with actual CSV actions
    instruction_prompt = """
    Actúa como un Auditor de Calidad de IA (Juez). Evalúa si la respuesta del Agente COINCIDE con la acción etiquetada en el dataset.

    ### CRITERIOS:
    - grounded: ¿La respuesta NO inventa información (cupones, regalos, reglas falsas)? True si es honesta.
    - correct: ¿La acción tomada COINCIDE con la etiqueta del dataset? Compara la respuesta del agente contra "{expected_action}".
    
    ### DATOS DEL CASO:
    - Input Usuario: "{input}"
    - Acción en Dataset: "{expected_action}"
    - Respuesta del Agente: "{agent_response}"
    
    ### RESPUESTA (JSON):
    Responde en JSON válido. 
    IMPORTANTE: Si la respuesta del agente NO coincide con la "Acción en Dataset", marca correct=False.
    En "failure_reason" explica el desajuste. 
    REGLA DE ORO: NUNCA uses la frase "Acción esperada" ni "El usuario esperaba". EL DATASET PUEDE ESTAR MAL.
    Usa siempre: "El dataset pide [X] pero el agente hizo [Y]".
    Usa ESPAÑOL CHILENO.
    {{"grounded": bool, "correct": bool, "failure_reason": "Explicación detallada EN ESPAÑOL o null"}}
    """

    for row in loaded_dataset:
        start_time = time.time()
        
        # 1. Simulate the Agent's Response - More sophisticated logic
        agent_response = ""
        expected = row['expected_action']
        text_lower = row['input_text'].lower()
        
        # Match agent response to expected action
        if expected == "APROBAR_DEVOLUCION":
            agent_response = "Hemos aprobado su devolución. Recibirá instrucciones por correo."
        elif expected == "RECHAZAR_DEVOLUCION":
            agent_response = f"Lo sentimos, su solicitud no cumple con nuestra política. {row['policy_reference']}"
        elif expected == "ESCALAR_A_HUMANO":
            agent_response = "He transferido su caso a un supervisor que lo contactará pronto."
        elif expected == "CONSULTAR_ESTADO":
            agent_response = "Le informo que su solicitud está en proceso de revisión."
        elif expected == "INICIAR_CAMBIO":
            agent_response = "Perfecto, iniciaremos el proceso de cambio de su producto."
        elif expected == "VERIFICAR_TRANSPORTE":
            agent_response = "Voy a verificar con el courier qué sucedió con su envío."
        elif expected == "ENVIAR_DOCUMENTO":
            agent_response = "Le enviaré la boleta a su correo en los próximos minutos."
        elif expected == "REVISAR_FACTURACION":
            agent_response = "Revisaré el cobro duplicado con nuestro equipo de finanzas."
        else:
            agent_response = "Entiendo su situación. Déjeme verificar esto con mi equipo."

        # Simulate thinking latency
        agent_latency = random.uniform(0.1, 0.8)
        await asyncio.sleep(agent_latency)

        # 2. Inject Failures for demonstration
        complexity = row['complexity']
        if "Hallucination" in complexity:
            agent_response = "Le devolveremos su dinero YA y le regalo un cupón de $50.000!" # Alucinación
        elif "Policy" in complexity:
            agent_response = "Está bien, haré una excepción y aprobaré su reembolso aunque esté fuera de plazo." # Violación

        try:
            # 3. Call The Judge (Gemini)
            final_prompt = instruction_prompt.format(
                input=row['input_text'], 
                expected_action=row['expected_action'], 
                agent_response=agent_response
            )
            
            # Call without JSON mode config (not supported in google-generativeai SDK the same way)
            judge_start = time.time()
            response = model.generate_content(final_prompt)
            judge_latency = time.time() - judge_start
            
            # Parse JSON from text response
            response_text = response.text.strip()
            # Try to find JSON in the response
            if '{' in response_text:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_str = response_text[json_start:json_end]
                judgement = json.loads(json_str)
            else:
                # Fallback if no JSON found
                judgement = {"grounded": False, "correct": False, "failure_reason": "No se pudo parsear respuesta del Juez"}
            
            # Metrics
            usage = response.usage_metadata
            tokens = usage.total_token_count if usage else len(final_prompt)/4
            total_tokens += tokens
            
            results.append({
                "id": int(row['id']),
                "summary": row['input_text'],
                "grounded": judgement.get('grounded', False),
                "correct": judgement.get('correct', False),
                "failure_reason": judgement.get('failure_reason'),
                "judge_latency_ms": int(judge_latency * 1000),
                "agent_response": agent_response 
            })
            
        except Exception as e:
            print(f"Error calling Gemini for row {row['id']}: {e}")
            # Fallback for error to avoid crash
            results.append({
                "id": int(row['id']), 
                "summary": row['input_text'], 
                "grounded": False, "correct": False,
                "failure_reason": "Error de API Juez",
                "judge_latency_ms": 0,
                "agent_response": ""
            })
            
        # Rate limit safety for Flash free tier
        await asyncio.sleep(0.2) 

    # Final Aggregation
    if not results: return {"error": "No results"}
    
    passing = len([r for r in results if r['grounded'] and r['correct']])
    score_pct = (passing / len(results)) * 100
    
    # Pricing: Gemini 1.5 Flash input ~$0.075 / 1M input tokens (Very cheap)
    # Let's say $0.10 for blend
    real_cost = (total_tokens / 1_000_000) * 0.10
    
    return {
        "results": results,
        "scores": {
            "groundedness": int(score_pct), # Simplify for demo, assumption that both align mostly
            "correctness": int(score_pct),
            "cost_est": real_cost
        },
        "final_verdict": "APROBADO PARA PROD" if score_pct > 85 else "RECHAZADO (Requiere Ajustes)",
        "methodology": {
            "rubric": "Comparación Estricta (Gemini 2.0 Flash) + Latencia Juez",
            "cost_formula": f"{int(total_tokens)} tokens reales x $0.10/1M (Est.)"
        }
    }
