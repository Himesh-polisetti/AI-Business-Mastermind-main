from fastapi import FastAPI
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
app=FastAPI(title=settings.app_name,version=settings.app_version,description='AI business intelligence platform: local LLM, persistent memory, Qdrant RAG, web research and LangGraph agents.')
for router in [health_router,llm_router,database_health_router,users_router,conversations_router,business_memory_router,knowledge_router,research_router,agents_router]:
    app.include_router(router,prefix=settings.api_v1_prefix)
@app.get('/',tags=['root'])
async def root():
    return {"message":f"Welcome to {settings.app_name} API","version":settings.app_version,"docs":"/docs","health":f"{settings.api_v1_prefix}/health","milestone":"Commit 6"}
