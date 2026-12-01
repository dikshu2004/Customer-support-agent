from rag.document_loader import load_documents
from rag.chunker import chunk_documents

documents = load_documents()

chunks = chunk_documents(documents)

print("Total documents:", len(documents))
print("Total chunks:", len(chunks))

for chunk in chunks[:5]:
    print("\nSource:", chunk["source"])
    print("Chunk index:", chunk["chunk_index"])
    print("Content:", chunk["content"][:100])