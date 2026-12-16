from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")

print("Qdrant connected successfully!")
print("Collections:", client.get_collections())