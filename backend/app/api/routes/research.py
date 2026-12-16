from urllib.parse import urlparse
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, HttpUrl
from backend.app.services.research import ResearchService
router=APIRouter(prefix='/research',tags=['web research'])
class SearchPayload(BaseModel): query: str=Field(min_length=3,max_length=1000)
class ExtractPayload(BaseModel): url: HttpUrl
@router.post('/search')
async def web_search(payload: SearchPayload):
    try:
        results=await ResearchService().search(payload.query)
        return {"query":payload.query,"results":results,"sources":[{"title":r['title'],"url":r['url']} for r in results if r.get('url')]}
    except Exception as exc: raise HTTPException(503,str(exc)) from exc
@router.post('/extract')
async def extract_page(payload: ExtractPayload):
    if urlparse(str(payload.url)).scheme not in {'http','https'}: raise HTTPException(400,'Only HTTP(S) URLs are allowed.')
    try: return await ResearchService().extract(str(payload.url))
    except Exception as exc: raise HTTPException(502,f'Could not extract source: {exc}') from exc
