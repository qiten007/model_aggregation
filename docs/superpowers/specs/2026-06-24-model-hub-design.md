# Model Hub — 大模型聚合代理平台设计文档

## 概述

面向开发者的 API 代理平台，聚合多个上游大模型平台（OpenRouter、Together AI、DeepInfra 等），提供统一的 OpenAI 兼容接口。

## 技术栈

- **后端**：Python FastAPI
- **管理面板**：Streamlit
- **配置**：YAML + 环境变量

## 架构

```
开发者 (curl/API) ──▶ FastAPI 代理端点 ──▶ 路由/转发引擎 ──▶ 上游平台
                           │                       (OpenRouter/Together/...)
                      Streamlit 管理面板
                      (仪表盘/模型列表/测试/日志)
```

## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/v1/chat/completions` | POST | OpenAI 兼容聊天补全（支持流式） |
| `/v1/models` | GET | 可用模型列表 |
| `/v1/health` | GET | 健康检查 |

## 模型配置

`config/models.yaml` 管理模型映射：

```yaml
models:
  - id: "gpt-4o"
    provider: "openrouter"
    upstream_model: "openai/gpt-4o"
    upstream_base_url: "https://openrouter.ai/api/v1"
```

密钥通过 `.env` 文件管理。

## 路由逻辑

1. 接收请求 → 解析模型名
2. 查配置找到 provider + upstream_model
3. 使用对应平台的 API key 转发请求
4. 返回结果（支持流式 SSE）

## 管理面板（Streamlit）

| 页面 | 功能 |
|------|------|
| 仪表盘 | 总请求数、成功率、各模型统计 |
| 模型列表 | 查看可用模型及状态 |
| API 测试 | 选择模型、输入消息、测试调用 |
| 日志 | 最近请求日志 |
| 配置 | 查看当前配置 |

## 错误处理

### API 错误响应格式

所有错误统一返回 OpenAI 兼容格式：

```json
{
  "error": {
    "message": "描述信息",
    "type": "类型",
    "code": "错误码",
    "param": null
  }
}
```

### 错误场景矩阵

| 场景 | HTTP 状态码 | 错误码 | 处理方式 |
|------|------------|--------|---------|
| 请求体 JSON 解析失败 | 400 | `invalid_request` | 返回解析错误详情 |
| 缺少必要字段（model、messages） | 400 | `missing_field` | 指明缺少哪个字段 |
| 模型不存在 | 404 | `model_not_found` | 返回 404 + 可用模型列表建议 |
| 请求体超过大小限制（1MB） | 413 | `payload_too_large` | 拒绝请求 |
| 上游 API key 未配置 | 503 | `provider_not_configured` | 提示配置对应平台的 key |
| 上游返回 401/403（key 无效/额度不足） | 502 | `upstream_auth_failed` | 透传上游错误信息 |
| 上游返回 429（速率限制） | 502 | `upstream_rate_limited` | 等待 1s 后重试 1 次，仍失败则透传 |
| 上游返回 5xx | 502 | `upstream_server_error` | 记录日志，透传错误 |
| 上游请求超时（默认 60s） | 504 | `upstream_timeout` | 记录日志，返回超时错误 |
| 流式响应中断 | 200（流式） | `stream_interrupted` | 自动重试最多 3 次，仍失败则返回已收到的内容 + 错误标记 |
| 不支持的 HTTP 方法 | 405 | `method_not_allowed` | 返回允许的方法列表 |
| 内部未知错误 | 500 | `internal_error` | 记录完整堆栈，返回通用错误 |

### 流式中断重试策略

1. 首次中断 → 等待 500ms 后重试
2. 第二次中断 → 等待 1s 后重试
3. 第三次中断 → 等待 2s 后重试
4. 三次均失败 → 返回已收到的内容片段 + `stream_interrupted` 错误标记

### 日志记录

所有错误记录到日志文件，包含：
- 请求 ID（UUID）
- 时间戳
- 模型名
- 上游平台
- 错误类型和详情
- 耗时

## 项目结构

```
model-hub/
├── main.py                 # FastAPI 入口
├── app/
│   ├── api.py              # API 路由
│   ├── router.py           # 模型路由/转发引擎
│   ├── models.py           # 数据模型
│   ├── config.py           # 配置加载
│   └── providers/          # 各平台适配器
│       ├── base.py
│       ├── openrouter.py
│       └── together.py
├── dashboard/
│   └── app.py              # Streamlit 面板
├── config/
│   └── models.yaml         # 模型配置
├── .env                    # 密钥
└── requirements.txt
```

## 非功能性设计

- 日志：文件日志 + 面板查看最近 100 条
- 配置热加载：修改 models.yaml 自动重载
- 启动：`uvicorn main:app` + `streamlit run dashboard/app.py`
- 部署：docker-compose 一键启动
