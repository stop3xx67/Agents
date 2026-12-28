from langgraph.graph import StateGraph, START, END
from schemas import AgentState
from nodes import planning, acting


graph = StateGraph(AgentState)
graph.add_node('planning', planning)
graph.add_node('acting', acting)

graph.add_edge(START, 'planning')
graph.add_edge('planning', 'acting')
graph.add_edge('acting', END)

app = graph.compile()
