from app import rag


def test_split_chunks_by_block():
    assert rag.split_chunks("A\nB\n\n\nC\n") == ["A\nB", "C"]


def test_cache_key_ignores_case_and_punctuation():
    assert rag.cache_key("Hoodie price??") == rag.cache_key("hoodie  PRICE")


def test_same_question_is_answered_from_cache(monkeypatch):
    calls = []
    monkeypatch.setattr(rag, "ask_gemini", lambda *a: calls.append(a) or "459k")

    assert rag.answer("hoodie price") == "459k"
    assert rag.answer("Hoodie price?") == "459k"
    assert len(calls) == 1


def test_follow_up_is_not_cached(monkeypatch, fake_redis):
    monkeypatch.setattr(rag, "ask_gemini", lambda *a: "yes")

    rag.answer("size M?", [{"role": "user", "text": "hoodie"}])

    assert fake_redis == {}
