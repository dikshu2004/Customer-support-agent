
from rag.embeddings import generate_embedding
from rag.vector_store import search_similar_chunks
questions = [
    "How long does shipping take?",
    "What payment methods do you accept?",
    "Can I return my headphones?",
    "What is the warranty period?",
    "What should I do if my product is damaged?"
]

for question in questions:
    print("\nQuestion:", question)

    query_embedding = generate_embedding(question)

    results = search_similar_chunks(query_embedding, limit=5)

    for result in results:
        print(
            f"Source: {result['source']} | "
            f"Chunk: {result['chunk_index']} | "
            f"Distance: {result['distance']:.4f}"
        )