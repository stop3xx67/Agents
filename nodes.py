from schemas import AgentState
from llm_client import create_llm_client
from prompts import PLANNING_PROMPT


def planning(state: AgentState):
    user_goal = state.goal
    client = create_llm_client()

    response = client.invoke(input=PLANNING_PROMPT.format(goal=user_goal))
    next_action = response.text

    return {
        'messages': state.messages + [next_action],
        'current_step': state.current_step + 1 
        }

