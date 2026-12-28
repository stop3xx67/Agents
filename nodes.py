from schemas import AgentState
from llm_client import create_llm_client
from prompts import PLANNING_PROMPT
from tools import text_search, calculator, read_local_file

TOOLS = {
    'text_search': text_search,
    'calculator': calculator,
    'read_local_file': read_local_file
}


def planning(state: AgentState):
    user_goal = state.goal
    client = create_llm_client()

    response = client.invoke(input=PLANNING_PROMPT.format(goal=user_goal))
    next_action = response.tool_calls
    print(next_action)

    return {
        'tool_calls': next_action,
        'current_step': state.current_step + 1 
        }


def acting(state: AgentState):
    tools = state.tool_calls
    observations = list()

    for tool in tools:
        tool_name = tool['name']
        tool_args =     tool['args']

        selected_tool = TOOLS[tool_name]
        result = selected_tool.invoke(tool_args)

        print(f"[TOOL]: {tool_name}")
        print(f"[ARGS]: {tool_args}")
        print(f"[RESULT]: {result}")

        observations.append(result)

    return {
        'observations': state.observations + observations
        }

