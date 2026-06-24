from abc import ABC, abstractmethod
from typing import Dict


class BaseProvider(ABC):
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def get_headers(self) -> Dict[str, str]:
        pass
