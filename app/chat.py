"""One chat turn: load the history, answer, save it again."""

import json

from app import clients, config, rag


def handle_message(message: str, session_id: str) -> str:
    r = clients.redis_client()
    key = f"chat:{session_id}"

    saved = r.get(key)
    history = json.loads(saved) if saved else []

    reply = rag.answer(message, history)

    history += [{"role": "user", "text": message}, {"role": "bot", "text": reply}]
    r.set(key, json.dumps(history[-config.MAX_HISTORY :]), ex=config.SESSION_TTL)
    return reply
