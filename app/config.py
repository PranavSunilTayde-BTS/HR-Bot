from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "HR Policy Assistant"
    app_host: str = "127.0.0.1"
    app_port: int = 8000

    policies_dir: str = "data/policies"
    indexes_dir: str = "data/indexes"

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_batch_size: int = 32
    chunk_target_chars: int = 2400
    chunk_overlap_ratio: float = 0.12

    retrieval_k: int = 8
    vector_k: int = 20
    keyword_k: int = 20
    similarity_threshold: float = 0.32

    llm_provider: str = "none"  # none, openai, or azure_openai
    openai_api_key: str = ""
    openai_base_url: str = ""
    openai_model: str = "gpt-4o-mini"
    azure_openai_endpoint: str = ""
    azure_openai_api_key: str = ""
    azure_openai_deployment: str = ""
    azure_openai_api_version: str = "2024-10-21"


settings = Settings()
