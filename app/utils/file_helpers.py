from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


UPLOAD_DIR = Path("uploads")

UPLOAD_DIR.mkdir(exist_ok=True)


async def save_uploaded_file(file: UploadFile):
    file_ext = Path(file.filename).suffix

    generated_name = f"{uuid4()}{file_ext}"

    file_path = UPLOAD_DIR / generated_name

    content = await file.read()

    with open(file_path, "wb") as f:
        f.write(content)

    return {
        "original_name": file.filename,
        "stored_name": generated_name,
        "file_path": str(file_path),
        "file_size": len(content)
    }