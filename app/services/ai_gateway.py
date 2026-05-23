import google.generativeai as genai

from app.core.config import settings


class AIGateway:

    @staticmethod
    async def generate_answer(
        query: str,
        chunks: list[str]
    ) -> str:

        genai.configure(
            api_key=settings.GEMINI_API_KEY
        )

        model = genai.GenerativeModel(
            "gemini-2.0-flash"
        )

        cleaned_chunks = []

        for idx, chunk in enumerate(chunks):

            chunk = chunk.replace("\n", " ").strip()

            # avoid huge OCR blobs
            if len(chunk) > 1200:
                chunk = chunk[:1200]

            cleaned_chunks.append(
                f"[Context {idx + 1}]\n{chunk}"
            )

        context = "\n\n".join(cleaned_chunks)

        prompt = f"""
You are an internal AI knowledge assistant.

Answer the user's question ONLY using the provided context.

Rules:
- Keep answer concise and professional
- Do not mention context chunks
- If answer is unavailable, say so clearly
- Avoid hallucinating details

User Question:
{query}

Retrieved Context:
{context}

Final Answer:
"""

        try:

            response = await model.generate_content_async(
                prompt
            )

            if not response.text:
                return "No relevant answer could be generated."

            return response.text.strip()

        except Exception as e:

            return f"AI generation failed: {str(e)}"