#!/bin/bash

# AI短剧平台启动脚本

echo "🎬 启动 AI短剧制作平台..."

# 检查Python版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python版本: $python_version"

# 检查是否安装了必要的依赖
echo "检查依赖..."
pip list | grep fastapi > /dev/null
if [ $? -ne 0 ]; then
    echo "正在安装依赖..."
    pip install -r ../requirements.txt
fi

# 检查环境变量
if [ ! -f ../.env ]; then
    echo "⚠️  警告: 未找到 .env 文件"
    echo "请复制 configs/env.example 为 .env 并配置相关参数"
    read -p "是否继续启动？(y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 启动服务
echo ""
echo "🚀 启动服务..."
echo "API文档: http://localhost:8000/docs"
echo "前端页面: 请用浏览器打开 frontend/index.html"
echo ""

python ../src/app.py

