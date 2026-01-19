#!/bin/bash

# 儿童咳嗽分析系统启动脚本

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║      儿童咳嗽分析系统 - Cough Analysis System           ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 未安装，请先安装 Python 3.8+"
    exit 1
fi

# 检查 FFmpeg 是否安装
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  警告: FFmpeg 未安装"
    echo "   Ubuntu/Debian: sudo apt-get install ffmpeg"
    echo "   macOS: brew install ffmpeg"
    exit 1
fi

# 检查 .env 文件是否存在
if [ ! -f .env ]; then
    echo "⚠️  警告: .env 文件不存在"
    echo "   复制 .env.example 并配置 API 密钥:"
    echo "   cp .env.example .env"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖..."
pip install -q -r requirements.txt

# 创建上传文件夹
mkdir -p uploads

# 启动应用
echo ""
echo "🚀 启动应用..."
echo ""
python app.py
