"""Connections to external services. Created on first use, then reused."""

from functools import lru_cache

import redis
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector

from app import config


@lru_cache
def redis_client() -> redis.Redis:
    return redis.from_url(config.env("REDIS_URL"), decode_responses=True)


def create_vector_store(reset: bool = False) -> PGVector:
    embeddings = GoogleGenerativeAIEmbeddings(
        model=config.EMBEDDING_MODEL, google_api_key=config.env("GEMINI_API_KEY")
    )
    return PGVector(
        embeddings=embeddings,
        collection_name=config.COLLECTION_NAME,
        connection=config.env("DATABASE_URL"),
        pre_delete_collection=reset,
    )


@lru_cache
def vector_store() -> PGVector:
    return create_vector_store()


@lru_cache
def llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=config.CHAT_MODEL,
        google_api_key=config.env("GEMINI_API_KEY"),
        timeout=60,
        max_retries=2,
    )
