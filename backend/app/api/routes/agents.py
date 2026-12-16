from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.app.agents.graph import business_graph
router=APIRouter(prefix='/agents',tags=['agentic business intelligence'])
class BusinessAnalysisRequest(BaseModel): question: str=Field(min_length=5,max_length=12000)
@router.post('/analyze')
async def analyze_business(payload: BusinessAnalysisRequest):
    try:
        result=await business_graph.ainvoke({"question":payload.question,"findings":[],"errors":[],"replans":0})
        return {"answer":result.get('final_answer') or result.get('draft'),"complexity":result.get('complexity'),"plan":result.get('plan',[]),"findings":result.get('findings',[]),"critique":result.get('critique'),"errors":result.get('errors',[])}
    except Exception as exc: raise HTTPException(503,f'Agent workflow failed: {exc}') from exc
