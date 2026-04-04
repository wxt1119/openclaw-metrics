#!/bin/bash
# OpenClaw 监控面板启动脚本

cd "$(dirname "$0")"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

# 检查Flask
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 安装 Flask..."
    pip3 install flask -q
fi

# 检查目录
mkdir -p templates

# 启动服务
echo "🚀 启动 OpenClaw 监控面板..."
python3 app.py