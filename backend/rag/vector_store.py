from database import get_connection, get_direct_connection


def store_chunks(chunks, replace_existing=True):
    with get_direct_connection() as connection:
        with connection.cursor() as cursor:
            if replace_existing:
                cursor.execute("TRUNCATE TABLE knowledge_base RESTART IDENTITY;")

            for chunk in chunks:
                embedding_text = str(chunk["embedding"])

                cursor.execute(
                    """
                    INSERT INTO knowledge_base
                    (content, source, chunk_index, embedding)
                    VALUES (%s, %s, %s, %s::vector)
                    """,
                    (
                        chunk["content"],
                        chunk["source"],
                        chunk["chunk_index"],
                        embedding_text,
                    ),
                )

        connection.commit()


def search_similar_chunks(query_embedding, limit=3, max_distance=0.75):
    embedding_text = str(query_embedding)

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    content,
                    source,
                    chunk_index,
                    embedding <=> %s::vector AS distance
                FROM knowledge_base
                WHERE (embedding <=> %s::vector) <= %s
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (embedding_text, embedding_text, max_distance, embedding_text, limit),
            )

            results = cursor.fetchall()

    return [
        {
            "content": row[0],
            "source": row[1],
            "chunk_index": row[2],
            "distance": row[3],
        }
        for row in results
    ]