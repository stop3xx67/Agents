from schemas import AgentState, PlanOutput, ObservationOutput
from llm_client import create_llm_client
from prompts import (
    PLANNING_PROMPT,
    PLAN_GENERATION_PROMPT,
    OBSERVATION_PROMPT,
    FINAL_ANSWER_PROMPT
)

from tools import text_search, calculator, read_local_file
from logger import logger


TOOLS = {
    'text_search': text_search,
    'calculator': calculator,
    'read_local_file': read_local_file
}


def planning(state: AgentState):
    logger.info("[NODE]: planning")
    logger.info("[PLANNER CONTEXT]: %s", state.notes)

    user_goal = state.goal
    client = create_llm_client(use_tools=True)

    prompt = PLANNING_PROMPT.format(
        goal=user_goal,
        plan=state.plan,
        notes=state.notes
    )

    response = client.invoke(input=prompt)
    next_action = response.tool_calls

    logger.info("[CURRENT_STEP]: %s", state.current_step)
    logger.info("[NEXT_ACTION]: %s", next_action)

    logger.info("[STATE UPDATE]: current_step=%s", state.current_step + 1)

    return {
        'tool_calls': next_action,
        'current_step': state.current_step + 1
    }


def find_previous_result(
    state: AgentState,
    tool_name: str,
    tool_args: dict
):
    for tool in state.tool_results:
        if (
            tool['tool_name'] == tool_name
            and tool['tool_args'] == tool_args
            and tool['tool_result']['error'] is None
        ):
            return tool['tool_result']

    return None


def acting(state: AgentState):
    logger.info("[NODE]: acting")

    tools = state.tool_calls

    has_progress = False

    tool_results = list()
    observations = list()

    for tool in tools:
        tool_name = tool['name']
        tool_args = tool['args']

        logger.info("[TOOL]: %s", tool_name)
        logger.info("[ARGS]: %s", tool_args)

        try:
            selected_tool = TOOLS[tool_name]

            if (result := find_previous_result(
                state, tool_name, tool_args
            )) is not None:
                logger.info("[CACHE HIT]: %s", tool_name)

            else:
                logger.info("[CACHE MISS]: %s", tool_name)

                result = selected_tool.invoke(tool_args)

                if result['error'] is None:
                    has_progress = True

        except Exception as e:
            result = {'error': str(e)}

        if result.get('error') is not None:
            logger.error("[TOOL ERROR]: %s", result['error'])

        logger.info("[RESULT]: %s", result)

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

    logger.info("[HAS_PROGRESS]: %s", has_progress)
    logger.info("[NO_PROGRESS_COUNT]: %s", state.no_progress_count)
    logger.info("[OBSERVATIONS]: %s", observations)
    logger.info(
        "[STATE UPDATE]: tool_results_count=%s",
        len(state.tool_results) + len(tool_results)
    )

    return {
        'no_progress_count': state.no_progress_count,
        'tool_results': state.tool_results + tool_results,
        'observations': observations
    }


def generate(state: AgentState):
    logger.info("[NODE]: generate")
    logger.info("[GOAL]: %s", state.goal)

    user_goal = state.goal
    client = create_llm_client(use_tools=False)
    client = client.with_structured_output(PlanOutput)

    prompt = PLAN_GENERATION_PROMPT.format(goal=user_goal)

    response = client.invoke(input=prompt)
    plan = response.plan

    logger.info("[PLAN]: %s", plan)
    logger.info("[DONE_CRITERIA]: %s", response.done_criteria)

    return {
        'plan': plan,
        'done_criteria': response.done_criteria
    }


def observation(state: AgentState):
    logger.info("[NODE]: observation")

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

    if stop_reason in ('max_steps_reached', 'no_progress'):
        logger.warning("[STOP_REASON]: %s", stop_reason)
    else:
        logger.info("[STOP_REASON]: %s", stop_reason)

    logger.info("[NOTES]: %s", response.notes)
    logger.info("[FINISHED]: %s", response.is_finished)

    return {
        'stop_reason': stop_reason,
        'notes': response.notes,
        'is_finished': response.is_finished
    }


def should_continue(state: AgentState):
    next_node = 'finalize' if state.stop_reason is not None else 'planning'

    logger.info("[ROUTING]: %s", next_node)

    return next_node


def finalize(state: AgentState):
    logger.info("[NODE]: finalize")

    client = create_llm_client(use_tools=False)

    prompt = FINAL_ANSWER_PROMPT.format(
        goal=state.goal,
        notes=state.notes,
        is_finished=state.is_finished,
        stop_reason=state.stop_reason
    )

    response = client.invoke(input=prompt)

    final_answer = response.text

    logger.info("[FINAL ANSWER]: %s", final_answer)

    return {
        'final_answer': final_answer
    }