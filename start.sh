#!/bin/bash

echo "🚀 启动ReAct工具集合"
echo "=" * 50

# 检查Python版本
echo "检查Python环境..."
python3 --version

# 检查依赖包
echo "检查依赖包..."
python3 -c "import flask, requests, openai, dotenv; print('✅ 所有依赖包已安装')" 2>/dev/null || {
    echo "❌ 缺少依赖包，正在安装..."
    pip3 install -r requirements.txt
}

# 检查环境变量文件
if [ ! -f ".env" ]; then
    echo "❌ 未找到.env文件，正在创建..."
    cp .env.example .env
    echo "⚠️  请编辑.env文件，填入您的API密钥"
    echo "   - SERPER_API_KEY: https://serper.dev/api-key"
    echo "   - OPENAI_API_KEY: https://platform.openai.com/api-keys"
    exit 1
fi

echo "✅ 环境检查完成"
echo ""

# 启动Web服务器
echo "🌐 启动Web服务器..."
echo "前端页面: http://localhost:8000"
echo "API接口: http://localhost:8000/api/"
echo ""
echo "按 Ctrl+C 停止服务器"
echo "=" * 50

python3 web_server.py
