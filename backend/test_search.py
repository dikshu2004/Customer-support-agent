
from rag.embeddings import generate_embedding
from rag.vector_store import search_similar_chunks


question = "Can I return my headphones after 5 days?"

query_embedding = generate_embedding(question)

results = search_similar_chunks(query_embedding)

print("Customer question:", question)
print("\nRelevant results:")

for result in results:
    print("\nSource:", result["source"])
    print("Chunk index:", result["chunk_index"])
    print("Distance:", result["distance"])
    print("Content:", result["content"])
