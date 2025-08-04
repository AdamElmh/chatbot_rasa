from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import httpx

# Import all your fetch functions here:
from backend.outils.fetchers import (
    fetch_active_agents,
    fetch_inactive_agents,
    fetch_agent,
    fetch_buildings,
    fetch_active_patrols,
    fetch_inactive_patrols,
    agents_for_patrol,
    fetch_active_checkpoints,
    fetch_inactive_checkpoints,
    fetch_kpis,
    fetch_groups,
    fetch_preferences,
    get_agent_location
)

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

# Helper to extract entities by name
def get_entity(entities, name):
    for ent in entities:
        if ent.get("entity") == name:
            return ent.get("value")
    return None

# Helper to call Phi-3 via Ollama
async def call_phi3(prompt: str) -> str:
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "phi3",
                "prompt": prompt,
                "stream": False
            },
            timeout=300.0
        )
        resp.raise_for_status()
        return resp.json().get("response", "")

@router.post("/chat")
async def chat(req: ChatRequest):
    # 1. NLU: Send to Rasa for intent & entities
    try:
        async with httpx.AsyncClient() as client:
            rasa_res = await client.post(
                "http://localhost:5005/model/parse",
                json={"text": req.message}
            )
            rasa_data = rasa_res.json()
    except Exception as e:
        raise HTTPException(502, f"Error contacting NLU: {e}")

    intent = rasa_data.get("intent", {}).get("name")
    entities = rasa_data.get("entities", [])

    # 2. Dispatch intent to correct fetcher
    try:
        if intent == "get_active_agents":
            data = await fetch_active_agents()
        elif intent == "get_inactive_agents":
            data = await fetch_inactive_agents()
        elif intent == "get_agent_info":
            agent_name = get_entity(entities, "agent_name")
            if not agent_name:
                return {"message": "Please specify the agent name."}
            data = await fetch_agent(name=agent_name)
        elif intent == "get_agent_location":
            agent_name = get_entity(entities, "agent_name")
            if agent_name:
                data = await get_agent_location(agent_name)
            else:
                return {"message": "Please specify which agent."}
        elif intent == "get_buildings":
            data = await fetch_buildings()
        elif intent == "get_active_patrols":
            data = await fetch_active_patrols()
        elif intent == "get_disabled_patrols":
            data = await fetch_inactive_patrols()
        elif intent == "get_agents_for_patrol":
            patrol_name = get_entity(entities, "patrol_name")
            if not patrol_name:
                return {"message": "Please specify the patrol name."}
            data = await agents_for_patrol(patrol_name)
        elif intent == "get_active_checkpoints":
            data = await fetch_active_checkpoints()
        elif intent == "get_disabled_checkpoints":
            data = await fetch_inactive_checkpoints()
        elif intent == "get_kpis" or intent == "get_dashboard":
            data = await fetch_kpis()
        elif intent == "get_groups":
            data = await fetch_groups()
        elif intent == "get_preferences":
            data = await fetch_preferences()
        elif intent == "nlu_fallback":
            return {"message": "Sorry, I didn't understand that. Try rephrasing your question."}
        else:
            return {"message": f"No handler for intent '{intent}'."}
    except Exception as e:
        raise HTTPException(502, f"Error fetching data: {e}")

    # 3. Prepare a prompt for Phi-3
    import json
    try:
        # Convert data to a short JSON for LLM (avoid huge dumps)
        if hasattr(data, "model_dump"):
            summary = data.model_dump()
        elif hasattr(data, "dict"):
            summary = data.dict()
        else:
            summary = data

        prompt = (
            f"You are playing the role of a chatbot part of an application that tracks resources related to security "
            f"guards\n"
            f"User asked: \"{req.message}\"\n"
            f"Here is the data from the system:\n{json.dumps(summary, indent=2)}\n\n"
            "Please generate a clear, concise, and helpful answer in English, suitable for a user."
        )
        llm_reply = await call_phi3(prompt)
    except Exception as e:
        raise HTTPException(502, f"Error generating LLM response: {e}")

    # 4. Return the LLM-generated message
    return {"message": llm_reply}
