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

        provider, _, err = engine.get_provider_for_model(model_id)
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

    while retries < max_retries:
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
            if retries < max_retries:
                import asyncio

                wait = 0.5 * (2 ** (retries - 1))
                await asyncio.sleep(wait)
            else:
                yield f"data: {json.dumps({'error': 'stream_interrupted', 'message': str(last_error)})}\n\n"
                return
