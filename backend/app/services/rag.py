from pathlib import Path
from uuid import uuid4
from pypdf import PdfReader
from qdrant_client import QdrantClient, models
from backend.app.core.config import get_settings
from backend.app.services.llm import OllamaService

class RAGService:
    def __init__(self):
        self.settings=get_settings(); self.client=QdrantClient(url=self.settings.qdrant_url, api_key=self.settings.qdrant_api_key or None)
        self.collection=self.settings.qdrant_collection

    def _ensure_collection(self, dimension: int):
        if not self.client.collection_exists(self.collection):
            self.client.create_collection(collection_name=self.collection, vectors_config=models.VectorParams(size=dimension,distance=models.Distance.COSINE))

    @staticmethod
    def read_file(path: Path) -> str:
        suffix=path.suffix.lower()
        if suffix=='.pdf':
            reader=PdfReader(str(path)); return '\n'.join(page.extract_text() or '' for page in reader.pages)
        if suffix in {'.txt','.md'}: return path.read_text(encoding='utf-8',errors='ignore')
        raise ValueError('Supported document formats are PDF, TXT and Markdown.')

    def split_text(self, text: str) -> list[str]:
        size=self.settings.rag_chunk_size; overlap=min(self.settings.rag_chunk_overlap,size//2)
        clean=' '.join(text.split())
        if not clean: return []
        chunks=[]; start=0
        while start<len(clean):
            end=min(start+size,len(clean));
            if end<len(clean):
                boundary=clean.rfind(' ',start,end)
                if boundary>start+size//2: end=boundary
            chunks.append(clean[start:end].strip())
            if end>=len(clean): break
            start=max(end-overlap,start+1)
        return chunks

    async def ingest_text(self, text: str, *, source: str, metadata: dict | None=None) -> dict:
        chunks=self.split_text(text)
        if not chunks: raise ValueError('The document contains no extractable text.')
        vectors=await OllamaService().embed(chunks); self._ensure_collection(len(vectors[0]))
        points=[]
        for chunk,vector,index in zip(chunks,vectors,range(len(chunks))):
            payload={"text":chunk,"source":source,"chunk_index":index,**(metadata or {})}
            points.append(models.PointStruct(id=str(uuid4()),vector=vector,payload=payload))
        self.client.upsert(collection_name=self.collection,points=points,wait=True)
        return {"source":source,"chunks_ingested":len(points),"collection":self.collection}

    async def search(self, query: str, limit: int | None=None) -> list[dict]:
        vector=(await OllamaService().embed([query]))[0]
        if not self.client.collection_exists(self.collection): return []
        hits=self.client.query_points(collection_name=self.collection,query=vector,limit=limit or self.settings.rag_top_k,with_payload=True).points
        return [{"text":h.payload.get("text",""),"source":h.payload.get("source","unknown"),"score":h.score,"metadata":{k:v for k,v in h.payload.items() if k not in {"text","source"}}} for h in hits]
