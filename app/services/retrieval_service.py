from sqlalchemy import text
from sqlalchemy.orm import Session
from app.services.embedding_service import EmbeddingService
import time
from app.db.models import QueryLog

class SearchService:

    @staticmethod
    def semantic_search(
        query: str,
        db: Session,
        limit: int = 5,
        file_type: str | None = None,
    ):
        start_time = time.time()

        query_embedding = EmbeddingService.generate_embedding(query)

        sql = text("""
            SELECT
                dc.id,
                dc.document_id,
                dc.chunk_index,
                dc.content,
                dc.embedding <=> CAST(:embedding AS vector) AS distance
            FROM document_chunks dc
            JOIN documents d
                ON dc.document_id = d.id
            WHERE (
                :file_type IS NULL
                OR d.file_type = :file_type
            )
            ORDER BY dc.embedding <=> CAST(:embedding AS vector)
            LIMIT :limit
        """)

        result = db.execute(
            sql,
            {
                "embedding": str(query_embedding),
                "limit": limit,
                "file_type": file_type
            }
        )

        rows = result.fetchall()

        matches = []

        for row in rows:

            matches.append({
                "chunk_id": str(row.id),
                "document_id": str(row.document_id),
                "chunk_index": row.chunk_index,
                "content": row.content,
                "score": round(1 - row.distance, 4)
            })

        duration_ms = int((time.time() - start_time) * 1000)

        log = QueryLog(
            query=query,
            top_k=limit,
            latency_ms=duration_ms
        )

        db.add(log)
        db.commit()

        return matches