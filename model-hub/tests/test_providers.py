import pytest
from app.providers.base import BaseProvider
from app.providers.openrouter import OpenRouterProvider
from app.providers.together import TogetherProvider


def test_base_provider_cannot_instantiate():
    with pytest.raises(TypeError):
        BaseProvider("sk-test", "https://test.com/v1")


def test_openrouter_provider_init():
    p = OpenRouterProvider("sk-or-test", "https://openrouter.ai/api/v1")
    assert p.api_key == "sk-or-test"
    assert p.base_url == "https://openrouter.ai/api/v1"
    assert p.name == "openrouter"


def test_together_provider_init():
    p = TogetherProvider("sk-tog-test", "https://api.together.xyz/v1")
    assert p.api_key == "sk-tog-test"
    assert p.base_url == "https://api.together.xyz/v1"
    assert p.name == "together"


def test_openrouter_headers():
    p = OpenRouterProvider("sk-or-test", "https://openrouter.ai/api/v1")
    headers = p.get_headers()
    assert headers["Authorization"] == "Bearer sk-or-test"
    assert headers["Content-Type"] == "application/json"


def test_together_headers():
    p = TogetherProvider("sk-tog-test", "https://api.together.xyz/v1")
    headers = p.get_headers()
    assert headers["Authorization"] == "Bearer sk-tog-test"
    assert headers["Content-Type"] == "application/json"
