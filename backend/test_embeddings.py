from rag.embeddings import generate_embedding

text = "What is the return policy?"

embedding = generate_embedding(text)

print("Embedding dimensions:", len(embedding))
print("Data type:", type(embedding))
print("First 5 values:", embedding[:5])