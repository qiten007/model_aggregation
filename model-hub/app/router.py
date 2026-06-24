from app.config import load_config, get_api_key, find_model
from app.providers import get_provider, get_provider_env_var


class RouteEngine:
    def __init__(self):
        self._config = load_config()

    def resolve_model(self, model_id: str) -> dict | None:
        return find_model(model_id)

    def get_available_models(self) -> list[str]:
        return [m["id"] for m in self._config["models"]]

    def get_provider_for_model(self, model_id: str):
        model_config = self.resolve_model(model_id)
        if model_config is None:
            return None, None, "model_not_found"

        provider_name = model_config["provider"]
        env_var = get_provider_env_var(provider_name)
        api_key = get_api_key(env_var) if env_var else None

        if api_key is None:
            return None, model_config, "provider_not_configured"

        provider = get_provider(
            provider_name,
            api_key,
            model_config["upstream_base_url"],
        )
        return provider, model_config, None


def create_engine() -> RouteEngine:
    return RouteEngine()
