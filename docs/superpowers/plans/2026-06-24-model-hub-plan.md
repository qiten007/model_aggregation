# Model Hub 实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 构建大模型聚合代理平台，提供 OpenAI 兼容 API 接口，聚合 OpenRouter、Together AI 等上游平台

**架构：** FastAPI 后端做请求转发 + Streamlit 管理面板，模型配置由 YAML 文件管理

**技术栈：** Python FastAPI, Streamlit, httpx, PyYAML, python-dotenv

---

### 任务 1：项目初始化与依赖配置

**文件：**
- 创建：`model-hub/requirements.txt`
- 创建：`model-hub/.env.example`
- 创建：`model-hub/config/models.yaml`

- [ ] **步骤 1：创建项目目录结构**

```bash
mkdir -p model-hub/app/providers model-hub/dashboard model-hub/config model-hub/tests
```

- [ ] **步骤 2：编写 requirements.txt**

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
httpx==0.27.0
pyyaml==6.0.2
python-dotenv==1.0.1
streamlit==1.38.0
pydantic==2.9.0
pytest==8.3.0
pytest-asyncio==0.24.0
httpx-sse==0.4.0
```

- [ ] **步骤 3：编写 .env.example**

```
OPENROUTER_API_KEY=sk-or-xxx
TOGETHER_API_KEY=xxx
DEEPINFRA_API_KEY=xxx
```

- [ ] **步骤 4：编写 config/models.yaml**

```yaml
models:
  - id: "gpt-4o"
    provider: "openrouter"
    upstream_model: "openai/gpt-4o"
    upstream_base_url: "https://openrouter.ai/api/v1"

  - id: "claude-sonnet-4"
    provider: "openrouter"
    upstream_model: "anthropic/claude-sonnet-4"
    upstream_base_url: "https://openrouter.ai/api/v1"

  - id: "deepseek-v3"
    provider: "together"
    upstream_model: "deepseek-ai/DeepSeek-V3"
    upstream_base_url: "https://api.together.xyz/v1"

  - id: "llama-3.1-70b"
    provider: "together"
    upstream_model: "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"
    upstream_base_url: "https://api.together.xyz/v1"
```

- [ ] **步骤 5：初始化 git 仓库并 commit**

```bash
cd model-hub
git init
git add requirements.txt .env.example config/models.yaml
git commit -m "chore: initialize project structure and dependencies"
```

---

### 任务 2：配置加载模块

**文件：**
- 创建：`model-hub/app/config.py`
- 创建：`model-hub/tests/test_config.py`

- [ ] **步骤 1：编写失败的测试**

```python
import pytest
import tempfile
import os
from app.config import load_config, get_api_key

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
    key = get_api_key("test", "TEST_KEY")
    assert key == "sk-test-123"

def test_get_api_key_missing_returns_none():
    key = get_api_key("nonexistent", "NONEXISTENT_KEY")
    assert key is None
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd model-hub && python -m pytest tests/test_config.py -v`
预期：FAIL，报错 "ModuleNotFoundError: No module named 'app'"

- [ ] **步骤 3：编写配置加载实现**

```python
# app/config.py
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

CONFIG_PATH = Path(__file__).parent.parent / "config" / "models.yaml"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_api_key(provider_name: str, env_var: str) -> str | None:
    return os.getenv(env_var)


def find_model(model_id: str) -> dict | None:
    config = load_config()
    for m in config["models"]:
        if m["id"] == model_id:
            return m
    return None
```

- [ ] **步骤 4：运行测试验证通过**

运行：`cd model-hub && python -m pytest tests/test_config.py -v`
预期：PASS

- [ ] **步骤 5：Commit**

```bash
git add app/config.py tests/test_config.py
git commit -m "feat: add config loading module"
```

---

### 任务 3：数据模型定义

**文件：**
- 创建：`model-hub/app/models.py`
- 创建：`model-hub/tests/test_models.py`

- [ ] **步骤 1：编写失败的测试**

```python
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
    assert err.error["message"] == "test error"
    assert err.error["code"] == "test_code"
    assert err.error["type"] == "api_error"
    assert err.status_code == 400
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd model-hub && python -m pytest tests/test_models.py -v`
预期：FAIL

- [ ] **步骤 3：编写数据模型实现**

```python
# app/models.py
from pydantic import BaseModel, Field
from typing import List, Optional


class Message(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[Message]
    stream: bool = False
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


class ErrorResponse(BaseModel):
    message: str
    code: str
    type: str = "api_error"
    status_code: int = 400
    param: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "error": {
                "message": self.message,
                "type": self.type,
                "code": self.code,
                "param": self.param,
            }
        }
```

- [ ] **步骤 4：运行测试验证通过**

运行：`cd model-hub && python -m pytest tests/test_models.py -v`
预期：PASS

- [ ] **步骤 5：Commit**

```bash
git add app/models.py tests/test_models.py
git commit -m "feat: add data models for API requests and errors"
```

---

### 任务 4：Provider 基类与适配器

**文件：**
- 创建：`model-hub/app/providers/__init__.py`
- 创建：`model-hub/app/providers/base.py`
- 创建：`model-hub/app/providers/openrouter.py`
- 创建：`model-hub/app/providers/together.py`
- 创建：`model-hub/tests/test_providers.py`

- [ ] **步骤 1：编写失败的测试**

```python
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
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd model-hub && python -m pytest tests/test_providers.py -v`
预期：FAIL

- [ ] **步骤 3：编写 Provider 基类**

```python
# app/providers/base.py
from abc import ABC, abstractmethod
from typing import Dict, Optional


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
```

- [ ] **步骤 4：编写 OpenRouter 适配器**

```python
# app/providers/openrouter.py
from .base import BaseProvider


class OpenRouterProvider(BaseProvider):
    @property
    def name(self) -> str:
        return "openrouter"

    def get_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
```

- [ ] **步骤 5：编写 Together AI 适配器**

```python
# app/providers/together.py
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
```

- [ ] **步骤 6：编写 providers/__init__.py**

```python
from .openrouter import OpenRouterProvider
from .together import TogetherProvider

PROVIDER_MAP = {
    "openrouter": OpenRouterProvider,
    "together": TogetherProvider,
}


def get_provider(provider_name: str, api_key: str, base_url: str):
    cls = PROVIDER_MAP.get(provider_name)
    if cls is None:
        raise ValueError(f"Unknown provider: {provider_name}")
    return cls(api_key, base_url)
```

- [ ] **步骤 7：运行测试验证通过**

运行：`cd model-hub && python -m pytest tests/test_providers.py -v`
预期：PASS

- [ ] **步骤 8：Commit**

```bash
git add app/providers/ tests/test_providers.py
git commit -m "feat: add provider base class and adapters"
```

---

### 任务 5：路由转发引擎

**文件：**
- 创建：`model-hub/app/router.py`
- 创建：`model-hub/tests/test_router.py`

- [ ] **步骤 1：编写失败的测试**

```python
import pytest
from app.router import RouteEngine, create_engine
from app.config import find_model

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
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd model-hub && python -m pytest tests/test_router.py -v`
预期：FAIL

- [ ] **步骤 3：编写路由引擎实现**

```python
# app/router.py
from app.config import load_config, get_api_key, find_model
from app.providers import get_provider

PROVIDER_KEY_MAP = {
    "openrouter": "OPENROUTER_API_KEY",
    "together": "TOGETHER_API_KEY",
}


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
            return None, None

        provider_name = model_config["provider"]
        env_var = PROVIDER_KEY_MAP.get(provider_name)
        api_key = get_api_key(provider_name, env_var) if env_var else None

        if api_key is None:
            return None, None

        provider = get_provider(
            provider_name,
            api_key,
            model_config["upstream_base_url"],
        )
        return provider, model_config


def create_engine() -> RouteEngine:
    return RouteEngine()
```

- [ ] **步骤 4：运行测试验证通过**

运行：`cd model-hub && python -m pytest tests/test_router.py -v`
预期：PASS

- [ ] **步骤 5：Commit**

```bash
git add app/router.py tests/test_router.py
git commit -m "feat: add route engine for model resolution"
```

---

### 任务 6：API 端点（核心代理）

**文件：**
- 创建：`model-hub/app/api.py`
- 创建：`model-hub/main.py`
- 创建：`model-hub/tests/test_api.py`

- [ ] **步骤 1：编写失败的测试**

```python
import pytest
from httpx import AsyncClient, ASGITransport
from app.api import create_app

@pytest.fixture
def app():
    return create_app()

@pytest.mark.asyncio
async def test_health_endpoint(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"

@pytest.mark.asyncio
async def test_models_endpoint(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/v1/models")
        assert resp.status_code == 200
        data = resp.json()
        assert "data" in data
        assert len(data["data"]) > 0

@pytest.mark.asyncio
async def test_chat_completion_missing_model(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/v1/chat/completions", json={"messages": []})
        assert resp.status_code == 400
        data = resp.json()
        assert "error" in data

@pytest.mark.asyncio
async def test_chat_completion_model_not_found(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/v1/chat/completions",
            json={"model": "nonexistent", "messages": [{"role": "user", "content": "hi"}]},
        )
        assert resp.status_code == 404
        data = resp.json()
        assert data["error"]["code"] == "model_not_found"

@pytest.mark.asyncio
async def test_method_not_allowed(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.put("/v1/chat/completions")
        assert resp.status_code == 405
```

- [ ] **步骤 2：运行测试验证失败**

运行：`cd model-hub && python -m pytest tests/test_api.py -v`
预期：FAIL

- [ ] **步骤 3：编写 API 路由实现**

```python
# app/api.py
import uuid
import time
import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from app.models import ChatCompletionRequest, ErrorResponse
from app.router import create_engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("model-hub")

engine = create_engine()


def create_app() -> FastAPI:
    app = FastAPI(title="Model Hub")

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        request_id = str(uuid.uuid4())
        start = time.time()
        response = await call_next(request)
        elapsed = time.time() - start
        logger.info(
            f"[{request_id}] {request.method} {request.url.path} "
            f"{response.status_code} {elapsed:.3f}s"
        )
        response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request, exc):
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                message=str(exc.detail),
                code="internal_error",
                status_code=exc.status_code,
            ).to_dict(),
        )

    @app.get("/v1/health")
    async def health():
        return {"status": "ok"}

    @app.get("/v1/models")
    async def list_models():
        models = engine.get_available_models()
        return {"data": [{"id": m, "object": "model"} for m in models]}

    @app.post("/v1/chat/completions")
    async def chat_completion(request: Request):
        body = await request.json()
        model_id = body.get("model")
        messages = body.get("messages")

        if not model_id:
            return JSONResponse(
                status_code=400,
                content=ErrorResponse(
                    message="Missing required field: model",
                    code="missing_field",
                    status_code=400,
                ).to_dict(),
            )
        if not messages:
            return JSONResponse(
                status_code=400,
                content=ErrorResponse(
                    message="Missing required field: messages",
                    code="missing_field",
                    status_code=400,
                ).to_dict(),
            )

        model_config = engine.resolve_model(model_id)
        if model_config is None:
            available = ", ".join(engine.get_available_models())
            return JSONResponse(
                status_code=404,
                content=ErrorResponse(
                    message=f"Model '{model_id}' not found. Available: {available}",
                    code="model_not_found",
                    status_code=404,
                ).to_dict(),
            )

        provider, _ = engine.get_provider_for_model(model_id)
        if provider is None:
            return JSONResponse(
                status_code=503,
                content=ErrorResponse(
                    message=f"Provider for '{model_id}' is not configured",
                    code="provider_not_configured",
                    status_code=503,
                ).to_dict(),
            )

        stream = body.get("stream", False)
        upstream_body = {
            "model": model_config["upstream_model"],
            "messages": messages,
            "stream": stream,
        }
        if body.get("temperature"):
            upstream_body["temperature"] = body["temperature"]
        if body.get("max_tokens"):
            upstream_body["max_tokens"] = body["max_tokens"]

        if stream:
            return StreamingResponse(
                _forward_stream(provider, upstream_body),
                media_type="text/event-stream",
            )
        else:
            return await _forward_sync(provider, upstream_body)

    return app


async def _forward_sync(provider, body: dict):
    import httpx
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.post(
                f"{provider.base_url}/chat/completions",
                headers=provider.get_headers(),
                json=body,
            )
            return JSONResponse(
                status_code=resp.status_code,
                content=resp.json(),
            )
        except httpx.TimeoutException:
            return JSONResponse(
                status_code=504,
                content=ErrorResponse(
                    message="Upstream request timed out",
                    code="upstream_timeout",
                    status_code=504,
                ).to_dict(),
            )


async def _forward_stream(provider, body: dict):
    import httpx
    import json
    from httpx_sse import aconnect_sse

    retries = 0
    max_retries = 3
    last_error = None

    while retries <= max_retries:
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with aconnect_sse(
                    client,
                    "POST",
                    f"{provider.base_url}/chat/completions",
                    headers=provider.get_headers(),
                    json=body,
                ) as event_source:
                    async for event in event_source.aiter_sse():
                        if event.data == "[DONE]":
                            yield "data: [DONE]\n\n"
                            return
                        yield f"data: {event.data}\n\n"
                    return
        except Exception as e:
            last_error = e
            retries += 1
            if retries <= max_retries:
                import asyncio
                wait = 0.5 * (2 ** (retries - 1))
                await asyncio.sleep(wait)
            else:
                yield f"data: {json.dumps({'error': 'stream_interrupted', 'message': str(last_error)})}\n\n"
                return
```

- [ ] **步骤 4：编写 main.py**

```python
# main.py
import uvicorn
from app.api import create_app

app = create_app()

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
```

- [ ] **步骤 5：运行测试验证通过**

运行：`cd model-hub && python -m pytest tests/test_api.py -v`
预期：PASS

- [ ] **步骤 6：Commit**

```bash
git add app/api.py main.py tests/test_api.py
git commit -m "feat: add API endpoints with streaming support"
```

---

### 任务 7：Streamlit 管理面板

**文件：**
- 创建：`model-hub/dashboard/app.py`

- [ ] **步骤 1：编写 Streamlit 面板**

```python
# dashboard/app.py
import streamlit as st
import httpx
import json
from datetime import datetime

API_BASE = "http://localhost:8000"

st.set_page_config(page_title="Model Hub Dashboard", layout="wide")
st.title("🤖 Model Hub 管理面板")

tab1, tab2, tab3, tab4 = st.tabs(["📊 仪表盘", "📋 模型列表", "🧪 API 测试", "📝 日志"])

with tab1:
    st.header("仪表盘")
    col1, col2, col3 = st.columns(3)
    try:
        resp = httpx.get(f"{API_BASE}/v1/health", timeout=5)
        col1.metric("服务状态", "✅ 运行中" if resp.status_code == 200 else "❌ 异常")
    except Exception:
        col1.metric("服务状态", "❌ 无法连接")

    try:
        resp = httpx.get(f"{API_BASE}/v1/models", timeout=5)
        if resp.status_code == 200:
            models = resp.json()["data"]
            col2.metric("可用模型数", len(models))
    except Exception:
        col2.metric("可用模型数", "N/A")

with tab2:
    st.header("可用模型列表")
    try:
        resp = httpx.get(f"{API_BASE}/v1/models", timeout=5)
        if resp.status_code == 200:
            models = resp.json()["data"]
            for m in models:
                st.code(f"  - {m['id']}")
        else:
            st.error("无法获取模型列表")
    except Exception as e:
        st.error(f"连接失败: {e}")

with tab3:
    st.header("API 测试")
    col1, col2 = st.columns([1, 1])

    with col1:
        try:
            resp = httpx.get(f"{API_BASE}/v1/models", timeout=5)
            model_options = [m["id"] for m in resp.json()["data"]] if resp.status_code == 200 else []
        except Exception:
            model_options = []

        model = st.selectbox("选择模型", model_options if model_options else ["（无法获取）"])
        prompt = st.text_area("输入消息", "Hello! 请用中文回复。", height=100)
        use_stream = st.checkbox("启用流式输出", value=True)

        if st.button("发送请求", type="primary"):
            if not model_options:
                st.error("无法获取模型列表，请确保服务已启动")
            else:
                with st.spinner("请求中..."):
                    try:
                        payload = {
                            "model": model,
                            "messages": [{"role": "user", "content": prompt}],
                            "stream": use_stream,
                        }
                        if use_stream:
                            placeholder = st.empty()
                            full_response = ""
                            with httpx.Client(timeout=60) as client:
                                with client.stream("POST", f"{API_BASE}/v1/chat/completions", json=payload) as resp:
                                    for line in resp.iter_lines():
                                        if line.startswith("data: ") and line != "data: [DONE]":
                                            try:
                                                data = json.loads(line[6:])
                                                if "choices" in data and len(data["choices"]) > 0:
                                                    delta = data["choices"][0].get("delta", {}).get("content", "")
                                                    full_response += delta
                                                    placeholder.markdown(full_response + "▌")
                                            except json.JSONDecodeError:
                                                pass
                            placeholder.markdown(full_response)
                        else:
                            resp = httpx.post(f"{API_BASE}/v1/chat/completions", json=payload, timeout=60)
                            if resp.status_code == 200:
                                data = resp.json()
                                content = data["choices"][0]["message"]["content"]
                                st.markdown(content)
                            else:
                                st.error(f"错误 {resp.status_code}: {resp.text}")
                    except Exception as e:
                        st.error(f"请求失败: {e}")

    with col2:
        st.subheader("请求详情")
        st.info("选择模型和输入消息后点击「发送请求」")

with tab4:
    st.header("最近日志")
    st.info("日志功能将在后续版本中完善")
    st.caption("当前日志输出在服务端控制台")
```

- [ ] **步骤 2：验证面板可启动**

运行：`cd model-hub && streamlit run dashboard/app.py --server.port 8501`
预期：Streamlit 启动成功，浏览器可访问

- [ ] **步骤 3：Commit**

```bash
git add dashboard/app.py
git commit -m "feat: add Streamlit management dashboard"
```

---

### 任务 8：Docker 部署配置

**文件：**
- 创建：`model-hub/Dockerfile`
- 创建：`model-hub/docker-compose.yml`
- 创建：`model-hub/.dockerignore`

- [ ] **步骤 1：编写 Dockerfile**

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000 8501

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port 8000 & streamlit run dashboard/app.py --server.port 8501 --server.address 0.0.0.0"]
```

- [ ] **步骤 2：编写 docker-compose.yml**

```yaml
version: "3.8"

services:
  model-hub:
    build: .
    ports:
      - "8000:8000"
      - "8501:8501"
    env_file:
      - .env
    volumes:
      - ./config:/app/config
      - ./logs:/app/logs
```

- [ ] **步骤 3：编写 .dockerignore**

```
__pycache__
*.pyc
.env
.git
tests
```

- [ ] **步骤 4：Commit**

```bash
git add Dockerfile docker-compose.yml .dockerignore
git commit -m "chore: add Docker deployment configuration"
```

---

### 任务 9：README 与使用说明

**文件：**
- 创建：`model-hub/README.md`

- [ ] **步骤 1：编写 README.md**

```markdown
# Model Hub

大模型聚合代理平台，提供 OpenAI 兼容 API 接口，聚合多个上游大模型平台。

## 快速开始

### 1. 配置

```bash
cp .env.example .env
# 编辑 .env 填入你的 API Key
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 启动服务

```bash
# 启动 API 服务
uvicorn main:app --reload --port 8000

# 新终端启动管理面板
streamlit run dashboard/app.py --server.port 8501
```

### 4. 使用 Docker

```bash
docker-compose up -d
```

## API 使用

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="any-key",  # 当前未校验
)

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(response.choices[0].message.content)
```

## 配置模型

编辑 `config/models.yaml` 添加或修改模型映射。

## 项目结构

```
model-hub/
├── main.py              # FastAPI 入口
├── app/
│   ├── api.py           # API 路由
│   ├── router.py        # 路由引擎
│   ├── models.py        # 数据模型
│   ├── config.py        # 配置加载
│   └── providers/       # 平台适配器
├── dashboard/
│   └── app.py           # Streamlit 面板
├── config/
│   └── models.yaml      # 模型配置
└── requirements.txt
```
```

- [ ] **步骤 2：Commit**

```bash
git add README.md
git commit -m "docs: add README with usage instructions"
```
