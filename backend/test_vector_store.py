from rag.document_loader import load_documents
from rag.chunker import chunk_documents
from rag.embeddings import generate_embedding
from rag.vector_store import store_chunks


documents = load_documents()

chunks = chunk_documents(documents)

for chunk in chunks:
    chunk["embedding"] = generate_embedding(chunk["content"])

print("Total chunks:", len(chunks))
print("Embedding dimensions:", len(chunks[0]["embedding"]))

store_chunks(chunks)

print("Chunks successfully stored in PostgreSQL!")