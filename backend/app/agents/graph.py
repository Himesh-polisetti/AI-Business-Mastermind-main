from langgraph.graph import StateGraph, START, END
from backend.app.agents.state import BusinessState
from backend.app.agents.nodes import supervisor, quick_answer, planner, execute, synthesis_agent, critic

def build_business_graph():
    g=StateGraph(BusinessState)
    for name,fn in [('supervisor',supervisor),('quick_answer',quick_answer),('planner',planner),('execute',execute),('synthesis',synthesis_agent),('critic',critic)]: g.add_node(name,fn)
    g.add_edge(START,'supervisor')
    g.add_conditional_edges('supervisor',lambda s:'quick_answer' if s['complexity']=='simple' else 'planner',{'quick_answer':'quick_answer','planner':'planner'})
    g.add_edge('quick_answer',END); g.add_edge('planner','execute'); g.add_edge('execute','synthesis'); g.add_edge('synthesis','critic')
    g.add_conditional_edges('critic',lambda s:'execute' if s.get('replan') else END,{'execute':'execute',END:END})
    return g.compile()
business_graph=build_business_graph()
