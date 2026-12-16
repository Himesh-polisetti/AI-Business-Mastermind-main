import asyncio
from langgraph.graph import StateGraph, START, END
from backend.app.agents.state import BusinessState
from backend.app.agents.nodes import supervisor, quick_answer, planner, knowledge_agent, market_agent, competitor_agent, finance_agent, supply_chain_agent, synthesis_agent, critic

def build_business_graph():
    graph=StateGraph(BusinessState)
    graph.add_node('supervisor',supervisor); graph.add_node('quick_answer',quick_answer); graph.add_node('planner',planner)
    graph.add_node('knowledge_agent',knowledge_agent); graph.add_node('market_agent',market_agent)
    graph.add_node('synthesis',synthesis_agent); graph.add_node('critic',critic)
    graph.add_edge(START,'supervisor')
    graph.add_conditional_edges('supervisor',lambda state: 'planner' if state.get('complexity') == 'complex' else 'quick_answer',{'planner':'planner','quick_answer':'quick_answer'})
    graph.add_edge('quick_answer',END)
    async def run_parallel(state):
        results=await asyncio.gather(knowledge_agent(state),market_agent(state),competitor_agent(state),finance_agent(state),supply_chain_agent(state),return_exceptions=True)
        findings=[]; errors=[]
        for result in results:
            if isinstance(result,Exception): errors.append(str(result))
            else: findings.extend(result.get('findings',[])); errors.extend(result.get('errors',[]))
        return {"findings":findings,"errors":errors}
    graph.add_node('parallel_research',run_parallel)
    graph.add_edge('planner','parallel_research'); graph.add_edge('parallel_research','synthesis')
    graph.add_edge('synthesis','critic')
    graph.add_conditional_edges('critic',lambda state: 'planner' if state.get('replan') else END,{'planner':'planner',END:END})
    return graph.compile()

business_graph=build_business_graph()
