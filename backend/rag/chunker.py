def chunk_documents(documents, chunk_size=400, overlap=50):
    all_chunks = []

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    for document in documents:
        content = document["content"]
        source = document["source"]

        start = 0
        chunk_index = 0

        while start < len(content):
            end = start + chunk_size

            chunk_text = content[start:end]

            if chunk_text.strip():
                all_chunks.append({
                    "content": chunk_text,
                    "source": source,
                    "chunk_index": chunk_index
                })

                chunk_index += 1

            start = end - overlap

    return all_chunks