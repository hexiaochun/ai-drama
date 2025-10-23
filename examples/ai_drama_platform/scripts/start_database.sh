#!/bin/bash
# AI短剧平台 - 数据库启动脚本

set -e

echo "=========================================="
echo "AI短剧平台 - PostgreSQL 数据库启动"
echo "=========================================="
echo ""

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker 未运行！"
    echo ""
    echo "请先启动 Docker Desktop："
    echo "  macOS: 打开 Applications/Docker.app"
    echo "  或在 Spotlight 搜索 'Docker' 并启动"
    echo ""
    exit 1
fi

echo "✅ Docker 正在运行"
echo ""

# 检查是否已有运行的容器
if docker ps -a --format '{{.Names}}' | grep -q '^ai_drama_postgres$'; then
    echo "发现已存在的数据库容器"
    
    if docker ps --format '{{.Names}}' | grep -q '^ai_drama_postgres$'; then
        echo "✅ 数据库容器已经在运行"
    else
        echo "启动已存在的容器..."
        docker start ai_drama_postgres
        echo "✅ 数据库容器已启动"
    fi
else
    echo "创建并启动新的数据库容器..."
    docker-compose -f ../database/docker-compose.yml up -d
    echo "✅ 数据库容器已创建并启动"
fi

echo ""
echo "等待数据库就绪..."
sleep 5

# 检查数据库健康状态
max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if docker exec ai_drama_postgres pg_isready -U drama_user -d ai_drama_platform > /dev/null 2>&1; then
        echo "✅ 数据库已就绪！"
        break
    fi
    
    attempt=$((attempt + 1))
    echo "等待中... ($attempt/$max_attempts)"
    sleep 1
done

if [ $attempt -eq $max_attempts ]; then
    echo "❌ 数据库启动超时"
    exit 1
fi

echo ""
echo "=========================================="
echo "数据库连接信息："
echo "=========================================="
echo "主机: localhost"
echo "端口: 5432"
echo "数据库: ai_drama_platform"
echo "用户名: drama_user"
echo "密码: drama_password_2024"
echo ""
echo "连接字符串："
echo "postgresql://drama_user:drama_password_2024@localhost:5432/ai_drama_platform"
echo ""
echo "=========================================="
echo "常用命令："
echo "=========================================="
echo "查看日志: docker-compose -f database/docker-compose.yml logs -f postgres"
echo "停止数据库: docker-compose -f database/docker-compose.yml stop"
echo "重启数据库: docker-compose -f database/docker-compose.yml restart"
echo "进入数据库: docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform"
echo ""
echo "🎉 数据库启动完成！现在可以运行测试脚本："
echo "   python tests/test_db_connection.py"
echo ""

