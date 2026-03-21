from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # AWS Bedrock
    aws_region: str = "us-east-1"
    bedrock_claim_extraction_model: str = (
        "us.anthropic.claude-3-5-haiku-20241022-v1:0"
    )
    bedrock_verification_model: str = "us.anthropic.claude-sonnet-4-20250514-v1:0"

    # Tavily
    tavily_api_key: str = ""

    # Auth
    api_key: str = ""  # If set, requests must include x-api-key header

    # App
    log_level: str = "INFO"
    cors_allowed_origins: list[str] = ["*"]
    max_claims_per_request: int = 10
    max_text_length: int = 5000

    model_config = {"env_file": ".env", "env_prefix": "FACTCHECK_"}


settings = Settings()
