import os
import yaml
from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

CONFIG_PATH = Path(__file__).parent.parent / "config" / "models.yaml"


@lru_cache(maxsize=1)
def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_api_key(env_var: str) -> str | None:
    return os.getenv(env_var)


def find_model(model_id: str) -> dict | None:
    config = load_config()
    for m in config["models"]:
        if m["id"] == model_id:
            return m
    return None


def clear_config_cache():
    load_config.cache_clear()
