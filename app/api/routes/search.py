import logging
from fastapi import APIRouter
from fastapi import Depends
from fastapi import Query
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.services.retrieval_service import SearchService
from app.services.ai_gateway import AIGateway


router = APIRouter()


@router.get("/search")
async def search_documents(
    query: str,
    limit: int = 5,
    file_type: str | None = Query(None),
    format_answer: bool = Query(True),
    db: Session = Depends(get_db)
):

    try:
        results = SearchService.semantic_search(
            query=query,
            db=db,
            limit=limit,
            file_type=file_type
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Extract chunk contents for LLM formatting
    chunks = [r.get("content") for r in results]
    logging.info(f"Found {len(chunks)} chunks for query: '{query}'")

    answer = None

    if format_answer and chunks:
        logging.info("Formatting answer with AIGateway...")
        try:
            answer = await AIGateway.generate_answer(query, chunks)
            logging.info(f"AIGateway generated answer: {answer[:100]}...")
        except Exception as e:
            # LLM failure shouldn't break search; include error info
            logging.error(f"AIGateway failed: {e}", exc_info=True)
            answer = (
            "Formatted AI response unavailable currently. "
            "Returning top semantic matches instead."
        )

    return {
        "query": query,
        "matches": results,
        "answer": answer
    }