from schemas import AgentState, PlanOutput, ObservationOutput
from llm_client import create_llm_client
from prompts import (PLANNING_PROMPT,
                     PLAN_GENERATION_PROMPT,
                     OBSERVATION_PROMPT)

from tools import text_search, calculator, read_local_file

TOOLS = {
    'text_search': text_search,
    'calculator': calculator,
    'read_local_file': read_local_file
}


def planning(state: AgentState):
    print("[PLANNER CONTEXT]:", state.observations)

    user_goal = state.goal
    client = create_llm_client(use_tools=True)

    prompt = PLANNING_PROMPT.format(
        goal=user_goal,
        plan=state.plan,
        observations=state.observations
    )

    response = client.invoke(input=prompt)
    next_action = response.tool_calls
    
    print(f"[CURRENT_STEP]: {state.current_step}")
    print(f"[NEXT_ACTION]: {next_action}")

    return {
        'tool_calls': next_action,
        'current_step': state.current_step + 1 
        }


def acting(state: AgentState):
    tools = state.tool_calls
    observations = list()

    for tool in tools:
        tool_name = tool['name']
        tool_args = tool['args']

        selected_tool = TOOLS[tool_name]
        result = selected_tool.invoke(tool_args)

        print(f"[TOOL]: {tool_name}")
        print(f"[ARGS]: {tool_args}")
        print(f"[RESULT]: {result}")

        observations.append(result)

    return {
        'observations': state.observations + observations
        }


def generate(state: AgentState):
    user_goal = state.goal
    client = create_llm_client(use_tools=False)
    client = client.with_structured_output(PlanOutput)

    response = client.invoke(input=PLAN_GENERATION_PROMPT.format(goal=user_goal))
    plan = response.plan

    print(f"[PLAN]: {plan}")

    return {
        'plan': plan
        }


def observation(state: AgentState):
    user_goal = state.goal
    client = create_llm_client(use_tools=False)
    client = client.with_structured_output(ObservationOutput)

    response = client.invoke(input=OBSERVATION_PROMPT.format(goal=user_goal, plan=state.plan, observations=state.observations))

    print(f"[FINISHED]: {response.is_finished}")

    return {
        'is_finished': response.is_finished
        }


def should_continue(state: AgentState):
    return 'END' if state.is_finished or state.current_step >= state.max_steps else 'planning'
