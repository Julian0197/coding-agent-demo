#!/bin/bash
# LangGraph 开发模式启动脚本

# 切换到脚本所在目录
cd "$(dirname "$0")"

# 确保依赖已安装
if ! python -c "import langchain" 2>/dev/null; then
    echo "📦 正在安装项目依赖..."
    if command -v uv &> /dev/null; then
        uv sync
    else
        pip install -e .
    fi
fi

# 使用 langgraph-cli 启动开发服务器
# --with-editable . 将项目以可编辑模式安装到 uvx 的隔离环境中
# 这样项目的依赖也会被安装
uvx --refresh --from "langgraph-cli[inmem]" --with-editable . --python 3.13 langgraph dev --no-browser --allow-blocking

