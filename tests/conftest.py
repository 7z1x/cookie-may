"""A fake Redis so tests run without internet or secrets."""

import pytest

from app import clients


class FakeRedis(dict):
    def set(self, key, value, ex=None):
        self[key] = value


@pytest.fixture(autouse=True)
def fake_redis(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(clients, "redis_client", lambda: fake)
    return fake
