from .base import BaseProvider
from .openrouter import OpenRouterProvider
from .together import TogetherProvider

PROVIDER_MAP = {
    "openrouter": OpenRouterProvider,
    "together": TogetherProvider,
}

PROVIDER_ENV_MAP = {
    "openrouter": "OPENROUTER_API_KEY",
    "together": "TOGETHER_API_KEY",
    "deepinfra": "DEEPINFRA_API_KEY",
}


def get_provider(provider_name: str, api_key: str, base_url: str) -> BaseProvider:
    cls = PROVIDER_MAP.get(provider_name)
    if cls is None:
        raise ValueError(f"Unknown provider: {provider_name}")
    return cls(api_key, base_url)


def get_provider_env_var(provider_name: str) -> str | None:
    return PROVIDER_ENV_MAP.get(provider_name)
