#!/bin/bash
# 应用单个数据库迁移脚本

set -e

if [ -z "$1" ]; then
    echo "用法: ./apply_migration.sh <migration_file>"
    echo "示例: ./apply_migration.sh ../database/migrations/20251018_150000_add_user_email.sql"
    exit 1
fi

MIGRATION_FILE=$1

if [ ! -f "$MIGRATION_FILE" ]; then
    echo "❌ 错误: 文件不存在: $MIGRATION_FILE"
    exit 1
fi

# 提取迁移版本号（文件名）
MIGRATION_VERSION=$(basename "$MIGRATION_FILE" .sql)

echo "=========================================="
echo "应用数据库迁移"
echo "=========================================="
echo "迁移文件: $MIGRATION_FILE"
echo "版本号: $MIGRATION_VERSION"
echo ""

# 检查 Docker 容器是否运行
if ! docker ps | grep -q ai_drama_postgres; then
    echo "❌ 错误: PostgreSQL 容器未运行"
    echo "请先启动数据库: ./scripts/start_database.sh"
    exit 1
fi

# 创建迁移记录表（如果不存在）
echo "检查迁移记录表..."
docker exec ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "
CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(255) PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);
" > /dev/null 2>&1

# 检查迁移是否已应用
ALREADY_APPLIED=$(docker exec ai_drama_postgres psql -U drama_user -d ai_drama_platform -t -c "
SELECT COUNT(*) FROM schema_migrations WHERE version = '$MIGRATION_VERSION';
" | xargs)

if [ "$ALREADY_APPLIED" -gt 0 ]; then
    echo "⚠️  警告: 此迁移已经应用过"
    read -p "是否要重新应用? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "取消应用迁移"
        exit 0
    fi
fi

# 应用迁移
echo "正在应用迁移..."
if docker exec -i ai_drama_postgres psql -U drama_user -d ai_drama_platform < "$MIGRATION_FILE"; then
    # 记录迁移
    docker exec ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "
    INSERT INTO schema_migrations (version, description)
    VALUES ('$MIGRATION_VERSION', '$(basename "$MIGRATION_FILE")')
    ON CONFLICT (version) DO UPDATE SET applied_at = CURRENT_TIMESTAMP;
    " > /dev/null 2>&1
    
    echo ""
    echo "✅ 迁移应用成功！"
    echo ""
    echo "迁移记录："
    docker exec ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "
    SELECT version, applied_at FROM schema_migrations WHERE version = '$MIGRATION_VERSION';
    "
else
    echo ""
    echo "❌ 迁移应用失败"
    exit 1
fi

