from fastapi import APIRouter
from fastapi import UploadFile
from fastapi import File
from fastapi import Depends
from fastapi import HTTPException
from app.services.parser_service import ParserService   
from sqlalchemy.orm import Session
from pathlib import Path
from app.utils.chunking import chunk_text
from app.db.session import get_db
from app.db.models import Document
from app.utils.file_helpers import save_uploaded_file
from fastapi import BackgroundTasks
from datetime import datetime
from app.db.models import DocumentChunk
from app.services.ingestion_service import IngestionService

router = APIRouter()


ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".md",
    ".py"
}


@router.post("/documents")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    ext = Path(file.filename).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="unsupported file type"
        )

    file_data = await save_uploaded_file(file)

    document = Document(
        filename=file_data["stored_name"],
        file_type=ext.replace(".", ""),
        file_size=file_data["file_size"],
        status="uploaded"
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    background_tasks.add_task(
        IngestionService.process_document,
        document,
        file_data["file_path"],
        db
    )


    return {
        "document_id": str(document.id),
        "filename": file_data["original_name"],
        "status": document.status
    }

@router.get("/documents/{document_id}/preview")
async def preview_document(
    document_id: str,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="document not found"
        )

    file_path = f"uploads/{document.filename}"

    parsed_text = ParserService.parse_file(file_path)

    return {
        "document_id": document_id,
        "preview": parsed_text[:3000]
    }


@router.get("/documents/{document_id}/chunks")
async def preview_chunks(
    document_id: str,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="document not found"
        )

    file_path = f"uploads/{document.filename}"

    parsed_text = ParserService.parse_file(file_path)

    chunks = chunk_text(parsed_text)

    return {
        "document_id": document_id,
        "total_chunks": len(chunks),
        "chunks": chunks[:5]
    }

@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="document not found"
        )

    try:

        # soft delete
        document.deleted_at = datetime.utcnow()
        document.status = "deleted"

        # remove chunks
        db.query(DocumentChunk).filter(
            DocumentChunk.document_id == document.id
        ).delete()

        db.commit()

        return {
            "message": "document deleted",
            "document_id": document_id
        }

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )    