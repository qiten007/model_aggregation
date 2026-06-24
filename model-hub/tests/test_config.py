import pytest
import tempfile
import os
from app.config import load_config, get_api_key, find_model, clear_config_cache


def setup_function():
    clear_config_cache()


def test_load_config_returns_models():
    config = load_config()
    assert "models" in config
    assert len(config["models"]) > 0
    assert "id" in config["models"][0]
    assert "provider" in config["models"][0]


def test_load_config_model_fields():
    config = load_config()
    model = config["models"][0]
    assert "upstream_model" in model
    assert "upstream_base_url" in model


def test_get_api_key_returns_env_var():
    os.environ["TEST_KEY"] = "sk-test-123"
    key = get_api_key("TEST_KEY")
    assert key == "sk-test-123"


def test_get_api_key_missing_returns_none():
    key = get_api_key("NONEXISTENT_KEY")
    assert key is None


def test_find_model_found():
    model = find_model("gpt-4o")
    assert model is not None
    assert model["id"] == "gpt-4o"
    assert model["provider"] == "openrouter"


def test_find_model_not_found():
    model = find_model("nonexistent-model")
    assert model is None
