from .base import BaseProvider


class TogetherProvider(BaseProvider):
    @property
    def name(self) -> str:
        return "together"

    def get_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
