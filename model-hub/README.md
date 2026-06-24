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
