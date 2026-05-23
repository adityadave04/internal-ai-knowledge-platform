from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str

    SUPABASE_URL: str | None = None
    SUPABASE_KEY: str | None = None

    GEMINI_API_KEY: str | None = None
    LLM_API_URL: str | None = None
    LLM_MODEL: str | None = None

    TESSERACT_CMD: str | None = None
    POPPLER_PATH: str | None = None

    class Config:
        env_file = ".env"

settings = Settings()