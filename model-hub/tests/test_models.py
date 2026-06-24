import pytest
from app.models import ChatCompletionRequest, ErrorResponse


def test_chat_completion_request_valid():
    data = {
        "model": "gpt-4o",
        "messages": [{"role": "user", "content": "Hello"}]
    }
    req = ChatCompletionRequest(**data)
    assert req.model == "gpt-4o"
    assert len(req.messages) == 1
    assert req.stream is False


def test_chat_completion_request_default_stream():
    data = {
        "model": "gpt-4o",
        "messages": [{"role": "user", "content": "Hello"}]
    }
    req = ChatCompletionRequest(**data)
    assert req.stream is False


def test_chat_completion_request_missing_model_fails():
    data = {
        "messages": [{"role": "user", "content": "Hello"}]
    }
    with pytest.raises(ValueError):
        ChatCompletionRequest(**data)


def test_chat_completion_request_missing_messages_fails():
    data = {"model": "gpt-4o"}
    with pytest.raises(ValueError):
        ChatCompletionRequest(**data)


def test_error_response_format():
    err = ErrorResponse(message="test error", code="test_code")
    result = err.to_dict()
    assert result["error"]["message"] == "test error"
    assert result["error"]["code"] == "test_code"
    assert result["error"]["type"] == "api_error"
    assert err.status_code == 400
