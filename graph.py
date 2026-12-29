from langgraph.graph import StateGraph, START, END
from schemas import AgentState
from nodes import planning, acting, generate, observation, should_continue


graph = StateGraph(AgentState)
graph.add_node('planning', planning)
graph.add_node('generate', generate)
graph.add_node('acting', acting)
graph.add_node('observation', observation)

graph.add_edge(START, 'generate')
graph.add_edge('generate', 'planning')
graph.add_edge('planning', 'acting')
graph.add_edge('acting', 'observation')

graph.add_conditional_edges(
    "observation",
    should_continue,
    {
        "END": END,
        "planning": "planning"
    }
)

app = graph.compile()
