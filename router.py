import heapq 
from models import Request, Agent 

class SmartRouter: 
    def __init__(self, weight_skill=10.0, weight_exp=2.0, weight_load=5.0): 
        self.weight_skill = weight_skill
        self.weight_exp = weight_exp
        self.weight_load = weight_load
        self.agents = {}  ## stored agents by their specific  IDs. 

    def add_agent(self, agent: Agent): 
        self.agents[agent.id] = agent 

    def calculate_score(self, request: Request, agent: Agent) -> float: 
        ## 1. skill match (by %). 
        if not request.required_skills: 
            skill_score = 1.0 
        else:
            matched = set(request.required_skills).intersection(set(agent.skills)) 
            skill_score = len(matched) / len(request.required_skills) 

        ## 2. match based on xp (raw count of similar resolved tickets). 
        exp_score = agent.resolved_categories.get(request.category, 0) 

        ## 3. load penalty (active tickets). 
        load_penalty = agent.active_tickets 

        return (self.weight_skill * skill_score) + (self.weight_exp * exp_score) - (self.weight_load * load_penalty) 

    def route_request(self, request: Request) -> Agent: 
        if not self.agents: 
            return None 

        agent_heap = [] 
        for agent in self.agents.values(): 
            if not agent.is_available: 
                continue 

            score = self.calculate_score(request, agent) 
            ## python heapq = min-heap. so, inverted the score to act as a max-heap. 
            heapq.heappush(agent_heap, (-score, agent.id)) 

            ## FIX: check if the heap is empty before popping. 
            if not agent_heap: 
                return None 

        ## pop the best agent (highest score). 
        best_agent_id = heapq.heappop(agent_heap)[1] 
        best_agent = self.agents[best_agent_id] 
        
        ## increasing load for testing. 
        best_agent.active_tickets += 1 
        return best_agent