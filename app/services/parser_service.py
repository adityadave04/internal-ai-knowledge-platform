from pathlib import Path
import io

from PIL import Image
import fitz
import pytesseract

from app.core.config import settings


if settings.TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD
class ParserService:

    @staticmethod
    def parse_file(file_path: str):

        ext = Path(file_path).suffix.lower()

        if ext == ".pdf":
            return ParserService._parse_pdf(file_path)

        elif ext in [".py", ".txt", ".md"]:
            return ParserService._parse_text_file(file_path)

        else:
            raise ValueError("unsupported file type")


    @staticmethod
    def _parse_pdf(file_path: str):

        text_parts = []

        doc = fitz.open(file_path)

        for page in doc:

            page_text = page.get_text("text")

            if page_text and page_text.strip():
                text_parts.append(page_text)

        # fallback OCR for scanned PDFs
        if not text_parts:

            print("normal extraction failed, trying OCR")

            for page in doc:

                matrix = fitz.Matrix(2, 2)
                pix = page.get_pixmap(matrix=matrix)
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))

                extracted = pytesseract.image_to_string(img)

                if extracted.strip():
                    text_parts.append(extracted)

        doc.close()

        print("parsed pages:", len(text_parts))

        return "\n".join(text_parts)


    @staticmethod
    def _parse_text_file(file_path: str):

        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()