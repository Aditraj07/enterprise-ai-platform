import chromadb
from chromadb.config import Settings
import requests

OLLAMA_HOST = "http://127.0.0.1:11434"
EMBED_MODEL = "mistral"

def get_chroma_client():
    return chromadb.PersistentClient(
        path="./local_vectordb",
        settings=Settings(anonymized_telemetry=False)
    )

def get_ollama_embedding(text: str) -> list:
    response = requests.post(
        f"{OLLAMA_HOST}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text},
        timeout=60
    )
    return response.json()["embedding"]

def add_documents_to_store(collection_name: str, chunks: list, doc_name: str):
    client = get_chroma_client()
    collection = client.get_or_create_collection(name=collection_name)
    embeddings, ids, metadatas = [], [], []
    for i, chunk in enumerate(chunks):
        embeddings.append(get_ollama_embedding(chunk))
        ids.append(f"{doc_name}_chunk_{i}")
        metadatas.append({"source": doc_name, "chunk_index": i})
    collection.upsert(ids=ids, embeddings=embeddings, documents=chunks, metadatas=metadatas)
    return len(chunks)

def query_vector_store(collection_name: str, query: str, top_k: int = 5) -> list:
    client = get_chroma_client()
    existing = [c.name for c in client.list_collections()]
    if collection_name not in existing:
        return []
    collection = client.get_collection(name=collection_name)
    query_emb = get_ollama_embedding(query)
    results = collection.query(query_embeddings=[query_emb], n_results=min(top_k, collection.count()))
    docs = []
    for i, doc in enumerate(results["documents"][0]):
        docs.append({"content": doc, "source": results["metadatas"][0][i]["source"], "chunk_idx": results["metadatas"][0][i]["chunk_index"]})
    return docs

def list_collections() -> list:
    return [c.name for c in get_chroma_client().list_collections()]
