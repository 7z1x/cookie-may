"""RAG core: find matching notes, then ask Gemini to answer."""

import logging
import re

from app import clients, config

log = logging.getLogger("uvicorn.error")

PROMPT = """You are the assistant of the Cookie May clothing store. Answer briefly and kindly,
in the same language the customer uses.
Use only the NOTES for facts about the store. If something is not there,
say you do not know yet and point to the email: hello@cookiemay.example.
If it is unclear which product is meant, ask back and list the options.

NOTES:
{context}

PREVIOUS CHAT:
{chat}

QUESTION: {question}"""


def split_chunks(text: str) -> list[str]:
    """One chunk = one block separated by a blank line."""
    return [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]


def search(question: str, k: int = 3) -> list[str]:
    results = clients.vector_store().similarity_search(
        f"task: search result | query: {question}", k=k
    )
    return [doc.metadata["original"] for doc in results]


def ask_gemini(question: str, history: list[dict] | None = None) -> str:
    history = history or []

    # the previous customer question is also used for searching
    previous = [m["text"] for m in history if m["role"] == "user"][-1:]
    context = "\n\n".join(search(" ".join(previous + [question])))

    chat = "\n".join(
        ("Customer: " if m["role"] == "user" else "Assistant: ") + m["text"] for m in history
    )
    prompt = PROMPT.format(context=context, chat=chat, question=question)
    return clients.llm().invoke(prompt).text


def cache_key(question: str) -> str:
    """Letter case and punctuation are ignored."""
    return "cache:" + " ".join(re.findall(r"\w+", question.lower()))


def answer(question: str, history: list[dict] | None = None) -> str:
    # follow-up answers depend on the chat, so they are not cached
    if history:
        return ask_gemini(question, history)

    r = clients.redis_client()
    key = cache_key(question)
    cached = r.get(key)
    if cached:
        log.info("Answered from cache")
        return cached

    log.info("Asking Gemini")
    reply = ask_gemini(question)
    r.set(key, reply, ex=config.CACHE_TTL)
    return reply
