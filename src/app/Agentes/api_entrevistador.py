from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import yaml
from fpdf import FPDF
from crewai import Agent, LLM, Task, Crew

ollama_llm = LLM(
    model="ollama/llama3:latest",
    base_url="http://localhost:11434",
    api_key="",
)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Endpoint para probar la conexión con Ollama
@app.get("/ollama_status")
async def ollama_status():
    import requests
    try:
        r = requests.get("http://localhost:11434")
        return JSONResponse(content={"ok": True, "status_code": r.status_code, "text": r.text[:200]})
    except Exception as e:
        return JSONResponse(content={"ok": False, "error": str(e)})

with open("entrevistador_config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)



# Utilidades para instanciar agentes y ejecutar el flujo
def get_agent_by_id(agent_id):
    agent_cfg = next(agent for agent in config["crew"]["agents"] if agent["id"] == agent_id)
    return Agent(
        role=agent_cfg["role"],
        description=agent_cfg["description"],
        goal=agent_cfg.get("goal", "Sin objetivo definido."),
        backstory=agent_cfg.get("backstory", "Sin backstory definido."),
        llm=ollama_llm,
        prompt_template=agent_cfg["prompt_template"]
    )



# Estado simple en memoria (por sesión/usuario)
user_states = {}



@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    user_id = data.get("user_id", "default")
    user_message = data.get("message", "")

    if user_id not in user_states:
        # El bot inicia la conversación con un saludo y explicación
        user_states[user_id] = {"step": 0, "answers": [], "greeted": True, "waiting_for_answer": False}
        saludo = (
            "¡Hola! Soy tu entrevistador virtual. Antes de comenzar, quiero explicarte que te haré algunas preguntas para personalizar el artículo de marketing. "
            "Si tienes dudas o quieres contarme algo antes de empezar, puedes hacerlo ahora. Cuando estés listo, dime 'listo' y comenzamos."
        )
        return {"response": saludo}

    state = user_states[user_id]
    # Si el usuario aún no ha dicho 'listo', permite conversación libre
    if state.get("greeted", False) and not state.get("started", False):
        if user_message.strip().lower() == "listo":
            state["started"] = True
            state["waiting_for_answer"] = True
            # Primer turno: InterviewAgent genera la primera pregunta
            interview_agent = get_agent_by_id("InterviewAgent")
            prompt = "Eres un entrevistador profesional de marketing. Inicia la entrevista con la primera pregunta relevante para conocer el contexto del usuario. Responde SOLO la pregunta."
            question = interview_agent.llm.call(prompt)
            state["history"] = []
            state["turns"] = 1
            return {"response": question}
        else:
            # Conversación libre antes de iniciar
            return {"response": "¿Tienes alguna otra duda o comentario antes de empezar? Cuando quieras, dime 'listo' y comenzamos con la primera pregunta."}

    # Flujo normal de preguntas dinámicas
    if state.get("waiting_for_answer", False):
        # Guardar respuesta y turno
        if "history" not in state:
            state["history"] = []
        if "turns" not in state:
            state["turns"] = 1
        state["history"].append({"user": user_message})
        state["waiting_for_answer"] = False
        # Si ya se llegó al máximo de 5 turnos, termina
        if state["turns"] >= 5:
            # Mensaje de cierre personalizado
            cierre = "¡Perfecto! Ya tengo toda la información que necesito. Ahora empezaré a generar el PDF con el resumen de la entrevista."
            # Pipeline final
            agent_objs = {}
            for agent_cfg in config["crew"]["agents"]:
                agent_objs[agent_cfg["id"]] = Agent(
                    role=agent_cfg["role"],
                    description=agent_cfg["description"],
                    goal=agent_cfg.get("goal", "Sin objetivo definido."),
                    backstory=agent_cfg.get("backstory", "Sin backstory definido."),
                    llm=ollama_llm,
                    prompt_template=agent_cfg["prompt_template"]
                )
            tasks = []
            for agent_cfg in config["crew"]["agents"]:
                print(f"[CREWAI] Creando tarea para agente: {agent_cfg['id']}")
                tasks.append(Task(
                    description=agent_cfg["prompt_template"],
                    agent=agent_objs[agent_cfg["id"]],
                    expected_output=""
                ))
            print("[CREWAI] Inicializando Crew con agentes y tareas...")
            crew = Crew(
                agents=list(agent_objs.values()),
                tasks=tasks
            )
            # Generar un resumen de la entrevista usando el InterviewAgent
            if "history" in state and len(state["history"]) > 0:
                if all("question" in h for h in state["history"]):
                    qa_pairs = "\n".join([f"Pregunta: {h['question']}\nRespuesta: {h['user']}" for h in state["history"]])
                else:
                    qa_pairs = "\n".join([f"Respuesta: {h['user']}" for h in state["history"]])
                resumen_prompt = (
                    "Eres un entrevistador profesional de marketing. Resume la siguiente entrevista en un solo párrafo claro y profesional, resaltando el contexto, necesidades y objetivos de la empresa para que otro agente pueda entender el caso de negocio:\n" +
                    qa_pairs
                )
                interview_agent = get_agent_by_id("InterviewAgent")
                user_input = interview_agent.llm.call(resumen_prompt)
            else:
                user_input = ""
            idioma = "español"  # O extraer de la última respuesta si lo deseas
            # (Optimización) Prints eliminados para mayor velocidad
            # (Optimización) Eliminar prints y debug innecesarios para mayor velocidad
            resultado = crew.kickoff(inputs={"empresa": user_input, "idioma": idioma})
            # (Optimización) Prints eliminados para mayor velocidad
            # Extraer el artículo final de cualquier estructura y asegurar string
            def extract_article(obj):
                if isinstance(obj, str):
                    return obj.strip()
                if isinstance(obj, dict):
                    # Busca primero la clave WritingExpertAgent
                    if "WritingExpertAgent" in obj and isinstance(obj["WritingExpertAgent"], str):
                        return obj["WritingExpertAgent"].strip()
                    # Si no, busca el string más largo en los valores
                    candidates = [extract_article(v) for v in obj.values()]
                    return max(candidates, key=lambda x: len(x) if isinstance(x, str) else 0, default="")
                if isinstance(obj, list):
                    candidates = [extract_article(v) for v in obj]
                    return max(candidates, key=lambda x: len(x) if isinstance(x, str) else 0, default="")
                return str(obj).strip() if obj is not None else ""
            final_text = extract_article(resultado)
            if not final_text or len(final_text.strip()) < 30:
                # Si el resultado es muy corto, guarda el string completo del resultado
                final_text = str(resultado).strip()
            # (Optimización) Prints eliminados para mayor velocidad
            user_states[user_id]["final_text"] = final_text
            return {"response": cierre, "pdf_url": f"/download_pdf/{user_id}"}
        # Si no, pedir siguiente pregunta dinámica
        interview_agent = get_agent_by_id("InterviewAgent")
        # El prompt incluye el historial y la última respuesta
        history_text = "\n".join([f"Usuario: {h['user']}" for h in state["history"]])
        prompt = (
            f"Eres un consultor profesional de marketing. Lleva una entrevista para conocer el contexto de la empresa del usuario, procesos, producto, publico objetivo, entre otras cosas que consideres importantes. "
            f"Historial hasta ahora:\n{history_text}\n\n"
            f"Acabas de recibir la respuesta: '{user_message}'.\n"
            f"Haz un comentario breve sobre la respuesta y luego formula la siguiente pregunta relevante. Si ya tienes suficiente información, responde con el siguiente mensaje exactamente: '¡Perfecto! Ya tengo toda la información que necesito. Ahora empezaré a generar el PDF con el resumen de la entrevista.' para terminar la entrevista."
        )
        next_q = interview_agent.llm.call(prompt)
        state["turns"] += 1
        cierre = "¡Perfecto! Ya tengo toda la información que necesito. Ahora empezaré a generar el PDF con el resumen de la entrevista."
        if next_q.strip() == cierre:
            # Pipeline final
            agent_objs = {}
            for agent_cfg in config["crew"]["agents"]:
                agent_objs[agent_cfg["id"]] = Agent(
                    role=agent_cfg["role"],
                    description=agent_cfg["description"],
                    goal=agent_cfg.get("goal", "Sin objetivo definido."),
                    backstory=agent_cfg.get("backstory", "Sin backstory definido."),
                    llm=ollama_llm,
                    prompt_template=agent_cfg["prompt_template"]
                )
            tasks = []
            for agent_cfg in config["crew"]["agents"]:
                print(f"[CREWAI] Creando tarea para agente: {agent_cfg['id']}")
                tasks.append(Task(
                    description=agent_cfg["prompt_template"],
                    agent=agent_objs[agent_cfg["id"]],
                    expected_output=""
                ))
            print("[CREWAI] Inicializando Crew con agentes y tareas...")
            crew = Crew(
                agents=list(agent_objs.values()),
                tasks=tasks
            )
            user_input = "\n".join([h["user"] for h in state["history"]])
            idioma = "español"  # O extraer de la última respuesta si lo deseas
            print(f"[CREWAI] Input inicial para el pipeline: {user_input} (idioma: {idioma})")
            resultado = crew.kickoff(inputs={"empresa": user_input, "idioma": idioma})
            print(f"[CREWAI] Resultado final del pipeline:\n{resultado}")
            # Si el resultado es un dict, extrae el artículo del WritingExpertAgent
            if isinstance(resultado, dict):
                # Busca la clave del WritingExpertAgent o la última clave
                article = resultado.get("WritingExpertAgent") or list(resultado.values())[-1]
            else:
                article = resultado
            final_text = article if isinstance(article, str) else str(article)
            user_states[user_id]["final_text"] = final_text
            return {"response": cierre, "pdf_url": f"/download_pdf/{user_id}"}
        state["waiting_for_answer"] = True
        return {"response": next_q}
    else:
        # Si el bot acaba de hacer una pregunta, espera la respuesta (no repite la pregunta)
        state["waiting_for_answer"] = True
        return {"response": None}


# Endpoint para descargar el PDF generado
@app.get("/download_pdf/{user_id}")
async def download_pdf(user_id: str):
    final_text = user_states.get(user_id, {}).get("final_text", "No hay contenido para este usuario.")
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    # Márgenes y fuente base
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)
    pdf.set_font("Arial", size=12)

    def add_markdown_line(line):
        line = line.rstrip()
        if line.startswith("# "):
            pdf.set_font("Arial", 'B', 18)
            pdf.ln(4)
            pdf.cell(0, 12, line[2:], ln=1)
            pdf.set_font("Arial", size=12)
        elif line.startswith("## "):
            pdf.set_font("Arial", 'B', 15)
            pdf.ln(2)
            pdf.cell(0, 10, line[3:], ln=1)
            pdf.set_font("Arial", size=12)
        elif line.startswith("### "):
            pdf.set_font("Arial", 'B', 13)
            pdf.cell(0, 8, line[4:], ln=1)
            pdf.set_font("Arial", size=12)
        elif line.startswith("- "):
            pdf.set_font("Arial", size=12)
            pdf.cell(5)
            pdf.cell(0, 8, u"• " + line[2:], ln=1)
        elif line.strip().startswith("| ") and line.strip().endswith("|"):
            # Tabla Markdown: solo mostrar como texto plano
            pdf.set_font("Arial", 'I', 11)
            pdf.multi_cell(0, 8, line)
            pdf.set_font("Arial", size=12)
        elif line.strip() == "":
            pdf.ln(4)
        else:
            pdf.set_font("Arial", size=12)
            pdf.multi_cell(0, 8, line)

    for line in final_text.split("\n"):
        add_markdown_line(line)

    pdf_bytes = pdf.output(dest='S').encode('latin1')
    return Response(pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=entrevista_{user_id}.pdf"})

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)