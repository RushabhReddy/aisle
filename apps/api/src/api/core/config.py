from pydantic_settings import BaseSettings, SettingsConfigDict

class Config(BaseSettings):
    GROQ_API_KEY: str
    GOOGLE_API_KEY: str

    QDRANT_URL: str = "http://qdrant:6333"
    POSTGRES_URL: str = "postgresql://langgraph_user:langgraph_password@postgres:5432/langgraph_db"

    # Separate Groq models, because each has its own free daily request limit.
    AGENT_MODEL: str = "openai/gpt-oss-120b"
    ROUTER_MODEL: str = "openai/gpt-oss-20b"
    FALLBACK_MODEL: str = "gemini-3.5-flash-lite"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

config = Config()
