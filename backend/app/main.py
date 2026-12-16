from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from secrets import compare_digest
from backend.app.api.routes.documents import router as documents_router
from backend.app.api.routes.business_memory import router as business_memory_router
from backend.app.api.routes.conversations import router as conversations_router
from backend.app.api.routes.database_health import router as database_health_router
from backend.app.api.routes.health import router as health_router
from backend.app.api.routes.llm import router as llm_router
from backend.app.api.routes.users import router as users_router
from backend.app.api.routes.knowledge import router as knowledge_router
from backend.app.api.routes.research import router as research_router
from backend.app.api.routes.agents import router as agents_router
from backend.app.core.config import get_settings
settings=get_settings()
# Tracing is opt-in; private inputs may be sent to LangSmith when enabled.
import os
if settings.langsmith_tracing and settings.langsmith_api_key:
    os.environ["LANGSMITH_TRACING"] = "true"
    os.environ["LANGSMITH_API_KEY"] = settings.langsmith_api_key
    os.environ["LANGSMITH_PROJECT"] = settings.langsmith_project
app=FastAPI(title=settings.app_name,version=settings.app_version,description='AI business intelligence platform: local LLM, persistent memory, Pinecone RAG, web research and LangGraph agents.')
for router in [health_router,llm_router,database_health_router,users_router,conversations_router,business_memory_router,knowledge_router,research_router,agents_router,documents_router]:
    app.include_router(router,prefix=settings.api_v1_prefix)
@app.get('/',tags=['root'])
async def root():
    return {"message":f"Welcome to {settings.app_name} API","version":settings.app_version,"docs":"/docs","health":f"{settings.api_v1_prefix}/health","milestone":"Commit 8"}

@app.middleware('http')
async def local_access(request: Request, call_next):
    # Single-operator prototype: optional shared key, not multi-user authentication.
    if settings.local_access_key and request.url.path.startswith(settings.api_v1_prefix) and not compare_digest(request.headers.get('x-access-key',''),settings.local_access_key):
        return JSONResponse({'detail':'Access key required'},status_code=401)
    return await call_next(request)
