
from rag.document_loader import load_documents
from rag.chunker import chunk_documents
from rag.embeddings import model


test_queries = [
    "Can I return my headphones after 5 days?",
    "When will my refund be processed?",
    "How long does shipping take?",
    "What warranty coverage is available for my product?",
    "My product arrived damaged. What should I do?"
]

experiments = [
    {"name": "A", "chunk_size": 200, "overlap": 30},
    {"name": "B", "chunk_size": 400, "overlap": 50},
    {"name": "C", "chunk_size": 600, "overlap": 100},
    {"name": "D", "chunk_size": 800, "overlap": 100}
]


documents = load_documents()


for experiment in experiments:
    print("\n" + "=" * 60)
    print(f"EXPERIMENT {experiment['name']}")
    print(f"Chunk size: {experiment['chunk_size']}")
    print(f"Overlap: {experiment['overlap']}")

    chunks = chunk_documents(
        documents,
        chunk_size=experiment["chunk_size"],
        overlap=experiment["overlap"]
    )

    print(f"Total chunks generated: {len(chunks)}")

    chunk_texts = [chunk["content"] for chunk in chunks]

    chunk_embeddings = model.encode(
        chunk_texts,
        normalize_embeddings=True
    )

    for question in test_queries:
        query_embedding = model.encode(
            question,
            normalize_embeddings=True
        )

        similarities = chunk_embeddings @ query_embedding
        distances = 1 - similarities

        top_indices = distances.argsort()[:3]

        print("\nQuestion:", question)
        print("Top 3 results:")

        for index in top_indices:
            result = chunks[index]

            print("\nSource:", result["source"])
            print("Chunk index:", result["chunk_index"])
            print("Cosine distance:", round(float(distances[index]), 4))
            print("Content:", result["content"])
