from langchain_aws import ChatBedrock

from fact_checker.config import settings


def get_extraction_llm() -> ChatBedrock:
    """Fast/cheap LLM for claim extraction."""
    return ChatBedrock(
        model_id=settings.bedrock_claim_extraction_model,
        region_name=settings.aws_region,
        model_kwargs={
            "temperature": 0.0,
            "max_tokens": 1024,
        },
    )


def get_verification_llm() -> ChatBedrock:
    """Reasoning LLM for cross-verification."""
    return ChatBedrock(
        model_id=settings.bedrock_verification_model,
        region_name=settings.aws_region,
        model_kwargs={
            "temperature": 0.0,
            "max_tokens": 2048,
        },
    )
