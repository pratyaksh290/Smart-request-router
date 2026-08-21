from fastapi import FastAPI, HTTPException
from models import Request, Agent
from router import SmartRouter

app = FastAPI(title="Smart Request Router")
routing_engine = SmartRouter()

@app.post("/agents/", summary="Add a new support agent")
def add_agent(agent: Agent):
    routing_engine.add_agent(agent)
    return {"status": "success", "message": f"Agent {agent.name} added to pool."}

@app.post("/route/", summary="Route an incoming request to the best agent")
def route_ticket(request: Request):
    assigned_agent = routing_engine.route_request(request)
    if not assigned_agent:
        raise HTTPException(status_code=404, detail="No available agents in the system.")
    
    return {
        "status": "success",
        "ticket_id": request.id,
        "assigned_to": assigned_agent.name,
        "agent_id": assigned_agent.id,
        "current_load": assigned_agent.active_tickets
    }

@app.get("/agents/", summary="List all agents and their current load")
def get_agents():
    return {"agents": routing_engine.agents}