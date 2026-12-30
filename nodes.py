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
        notes=state.notes
    )

    response = client.invoke(input=prompt)
    next_action = response.tool_calls
    
    print(f"[CURRENT_STEP]: {state.current_step}")
    print(f"[NEXT_ACTION]: {next_action}")

    print(f'[NO_PROGRESS_COUNT] {state.no_progress_count}')

    return {
        'tool_calls': next_action,
        'current_step': state.current_step + 1 
        }


def find_previous_result(state: AgentState, tool_name: str, tool_args: dict):
    for tool in state.tool_results:
        if tool['tool_name'] == tool_name and tool['tool_args'] == tool_args and tool['tool_result']['error'] is None:
            return tool['tool_result']
        
    return None


def acting(state: AgentState):
    tools = state.tool_calls

    has_progress = False

    tool_results = list()
    observations = list()

    for tool in tools:
        tool_name = tool['name']
        tool_args = tool['args']

        try:
            selected_tool = TOOLS[tool_name]

            if (result := find_previous_result(state, tool_name, tool_args)) is not None:
                print(f"[CACHE HIT]: {tool_name}")
            else:
                result = selected_tool.invoke(tool_args)
                print(f"[CACHE MISS]: {tool_name}")

                if result['error'] is None:
                    has_progress = True

        except Exception as e:
            result = {'error': str(e)}
            print(f"[ERROR]: {e}")

        print(f"[TOOL]: {tool_name}")
        print(f"[ARGS]: {tool_args}")
        print(f"[RESULT]: {result}")

        tool_results.append({
            'tool_result': result,
            'tool_name': tool_name,
            'tool_args': tool_args
            })

        observations.append({
            'tool_result': result,
            'tool_name': tool_name,
            'tool_args': tool_args
            })

    if has_progress:
        state.no_progress_count = 0
    else:
        state.no_progress_count += 1


    return {
        'no_progress_count': state.no_progress_count,
        'tool_results': state.tool_results + tool_results,
        'observations': observations
        }


def generate(state: AgentState):
    user_goal = state.goal
    client = create_llm_client(use_tools=False)
    client = client.with_structured_output(PlanOutput)

    prompt = PLAN_GENERATION_PROMPT.format(goal=user_goal)

    response = client.invoke(input=prompt)
    plan = response.plan

    print(f"[PLAN]: {plan}")

    return {
        'plan': plan,
        'done_criteria': response.done_criteria
        }


def observation(state: AgentState):
    user_goal = state.goal
    client = create_llm_client(use_tools=False)
    client = client.with_structured_output(ObservationOutput)

    prompt = OBSERVATION_PROMPT.format(
        goal=user_goal,
        plan=state.plan,
        observations=state.observations,
        notes=state.notes,
        done_criteria=state.done_criteria
        )

    response = client.invoke(input=prompt)

    if response.is_finished:
        stop_reason = 'goal_completed'
    elif state.current_step >= state.max_steps:
        stop_reason = 'max_steps_reached'
    elif state.no_progress_count >= state.max_no_progress:
        stop_reason = 'no_progress'
    else:
        stop_reason = None

    print(f"[STOP_REASON]: {stop_reason}")

    print(f"[NOTES]: {response.notes}")
    print(f"[FINISHED]: {response.is_finished}")

    return {
        'stop_reason': stop_reason,
        'notes': response.notes,
        'is_finished': response.is_finished
        }


def should_continue(state: AgentState):
    return 'END' if state.stop_reason is not None else 'planning'
