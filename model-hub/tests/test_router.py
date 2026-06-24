import pytest
from app.router import RouteEngine, create_engine


def test_create_engine():
    engine = create_engine()
    assert engine is not None


def test_engine_resolve_model_found():
    engine = create_engine()
    model_config = engine.resolve_model("gpt-4o")
    assert model_config is not None
    assert model_config["id"] == "gpt-4o"


def test_engine_resolve_model_not_found():
    engine = create_engine()
    model_config = engine.resolve_model("nonexistent-model")
    assert model_config is None


def test_engine_get_available_models():
    engine = create_engine()
    models = engine.get_available_models()
    assert len(models) > 0
    assert "gpt-4o" in models
