import logging
from fastapi import FastAPI

from app.api.router import api_router


# Configure logging
logging.basicConfig(level=logging.INFO)


app = FastAPI(
    title="Internal AI Knowledge Platform",
    version="1.0.0"
)


app.include_router(api_router)


@app.get("/")
async def root():
    return {
        "message": "AI Knowledge Platform running"
    }