import yaml
import os
from crewai import Agent, Task, Crew
from crewai import LLM  # Add this import if LLM is provided by crewai

ollama_llm = LLM(
        model="ollama/llama3:latest",
        base_url="http://localhost:11434",
        api_key="",
)

# Cargar configuración YAML
with open("entrevistador_config.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)


# Crear todos los agentes usando ollama_llm
agent_objs = {}
for agent_cfg in config["crew"]["agents"]:
    agent_objs[agent_cfg["id"]] = Agent(
        role=agent_cfg["role"],
        goal=agent_cfg["description"],
        backstory=agent_cfg["prompt_template"],
        llm=ollama_llm
    )

# Crear las tareas (una por agente, usando el prompt como descripción)
tasks = []
for agent_cfg in config["crew"]["agents"]:
    tasks.append(Task(
        description=agent_cfg["prompt_template"],
        agent=agent_objs[agent_cfg["id"]],
        expected_output=""
    ))

# Crear el crew con todos los agentes y tareas
crew = Crew(
    agents=list(agent_objs.values()),
    tasks=tasks
)

if __name__ == "__main__":
    resultado = crew.kickoff(inputs={"empresa": "Describe aquí la empresa a entrevistar"})
    print(resultado)