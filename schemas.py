from pydantic import BaseModel


class AgentState(BaseModel):
    goal: str
    messages: list[str] = []
    current_step: int = 0
    max_steps: int = 5
    final_answer: str = None



