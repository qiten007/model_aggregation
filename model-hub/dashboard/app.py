# dashboard/app.py
import streamlit as st
import httpx
import json
from datetime import datetime

import os

API_BASE = os.getenv("MODEL_HUB_API_BASE", "http://localhost:8000")

st.set_page_config(page_title="Model Hub Dashboard", layout="wide")
st.title("🤖 Model Hub 管理面板")

tab1, tab2, tab3, tab4 = st.tabs(["📊 仪表盘", "📋 模型列表", "🧪 API 测试", "📝 日志"])

with tab1:
    st.header("仪表盘")
    col1, col2 = st.columns(2)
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
