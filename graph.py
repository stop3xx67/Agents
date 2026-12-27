from langgraph.graph import StateGraph, START, END
from schemas import AgentState
from nodes import planning


graph = StateGraph(AgentState)
graph.add_node('planning', planning)

graph.add_edge(START, 'planning')
graph.add_edge('planning', END)

app = graph.compile()
