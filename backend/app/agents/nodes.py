import asyncio
from backend.app.agents.state import BusinessState
from backend.app.services.llm import OllamaService
from backend.app.services.research import ResearchService
from backend.app.services.rag import RAGService
from backend.app.core.config import get_settings

async def supervisor(state: BusinessState) -> dict:
    q=state['question']; complexity='complex' if len(q)>220 or any(k in q.lower() for k in ['compare','market','competitor','strategy','feasibility','comprehensive']) else 'simple'
    return {"complexity":complexity}
async def quick_answer(state: BusinessState) -> dict:
    result=await OllamaService().generate([{'role':'user','content':state['question']}])
    return {'final_answer':result['content']}

async def planner(state: BusinessState) -> dict:
    prompt=f"Create a concise 3-5 step business research plan for this request. Return numbered steps only.\nRequest: {state['question']}"
    try:
        result=await OllamaService().generate([{"role":"user","content":prompt}])
        plan=[line.strip(' -0123456789.	') for line in result['content'].splitlines() if line.strip()]
    except Exception:
        plan=['Retrieve relevant business knowledge','Research market and competitors where live search is configured','Synthesize evidence, assumptions and recommendations']
    return {"plan":plan[:6] or ['Analyze the request'],"replans":state.get('replans',0)}
async def knowledge_agent(state: BusinessState) -> dict:
    try:
        hits=await RAGService().search(state['question'])
        return {"findings":[{"agent":"knowledge","items":hits}] if hits else []}
    except Exception as exc: return {"findings":[],"errors":[f'Knowledge agent: {exc}']}
async def market_agent(state: BusinessState) -> dict:
    try:
        results=await ResearchService().search(state['question'])
        return {"findings":[{"agent":"market_research","items":results}]}
    except Exception as exc: return {"findings":[],"errors":[f'Market research agent: {exc}']}

async def _web_specialist(state: BusinessState, label: str, suffix: str) -> dict:
    try:
        results=await ResearchService().search(f"{state['question']} {suffix}")
        return {"findings":[{"agent":label,"items":results}]}
    except Exception as exc:
        return {"findings":[],"errors":[f'{label}: {exc}']}

async def competitor_agent(state: BusinessState) -> dict:
    return await _web_specialist(state,'competitor_analysis','competitors pricing positioning customer segments')

async def finance_agent(state: BusinessState) -> dict:
    return await _web_specialist(state,'financial_feasibility','startup costs operating costs unit economics break even industry benchmarks')

async def supply_chain_agent(state: BusinessState) -> dict:
    return await _web_specialist(state,'supply_chain','suppliers raw materials sourcing logistics supply chain risks')

async def synthesis_agent(state: BusinessState) -> dict:
    findings=state.get('findings',[])
    prompt=("You are an evidence-conscious business intelligence analyst. Answer the user's request using the findings below. "
            "Separate sourced facts from assumptions, include source URLs where present, identify missing evidence, and never invent market statistics.\n"
            f"Request: {state['question']}\nPlan: {state.get('plan',[])}\nFindings: {findings}")
    result=await OllamaService().generate([{"role":"user","content":prompt}])
    return {"draft":result['content']}
async def critic(state: BusinessState) -> dict:
    draft=state.get('draft','')
    if not draft.strip():
        return {"critique":"No draft was generated.","final_answer":"The workflow could not generate a response. Check Ollama connectivity and try again.","replan":False}
    prompt=f"Review this business analysis for unsupported claims, missing caveats, and actionable clarity. Reply APPROVED if it is acceptable; otherwise give concise corrections.\n{draft}"
    try:
        result=await OllamaService().generate([{"role":"user","content":prompt}]); review=result['content']
    except Exception:
        review='Review unavailable; preserve caveats and validate claims independently.'
    approved=review.strip().upper().startswith('APPROVED')
    can_replan=not approved and state.get('replans',0)<get_settings().agent_max_replans
    if can_replan:
        return {"critique":review,"replan":True,"replans":state.get('replans',0)+1}
    final=draft if approved else draft+'\n\nQuality review notes: '+review
    return {"critique":review,"final_answer":final,"replan":False}
