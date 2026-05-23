from sqlalchemy.orm import Session

from app.db.models import DocumentChunk

from app.services.parser_service import ParserService
from app.services.embedding_service import EmbeddingService

from app.utils.chunking import chunk_text


class IngestionService:

    @staticmethod
    def process_document(
        document,
        file_path: str,
        db: Session
    ):

        parsed_text = ParserService.parse_file(file_path)

        chunks = chunk_text(parsed_text)

        saved_count = 0

        for idx, chunk in enumerate(chunks):

            embedding = EmbeddingService.generate_embedding(chunk)

            chunk_row = DocumentChunk(
                document_id=document.id,
                chunk_index=idx,
                content=chunk,
                embedding=embedding,
                token_count=len(chunk.split())
            )

            db.add(chunk_row)

            saved_count += 1

        document.status = "processed"

        db.commit()

        print(f"saved chunks: {saved_count}")

        return saved_count