#!/bin/bash
# 应用所有未执行的数据库迁移脚本

set -e

echo "=========================================="
echo "应用所有数据库迁移"
echo "=========================================="
echo ""

# 检查 Docker 容器是否运行
if ! docker ps | grep -q ai_drama_postgres; then
    echo "❌ 错误: PostgreSQL 容器未运行"
    echo "请先启动数据库: ./scripts/start_database.sh"
    exit 1
fi

# 创建迁移记录表（如果不存在）
echo "初始化迁移记录表..."
docker exec ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "
CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(255) PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);
" > /dev/null 2>&1

# 检查是否有迁移文件
if [ ! -d "../database/migrations" ] || [ -z "$(ls -A ../database/migrations/*.sql 2>/dev/null)" ]; then
    echo "⚠️  没有找到迁移文件"
    echo "提示: 使用 ./scripts/create_migration.sh <name> 创建新迁移"
    exit 0
fi

# 统计信息
TOTAL_MIGRATIONS=0
APPLIED_MIGRATIONS=0
SKIPPED_MIGRATIONS=0

# 遍历所有迁移文件（按文件名排序）
for MIGRATION_FILE in ../database/migrations/*.sql; do
    TOTAL_MIGRATIONS=$((TOTAL_MIGRATIONS + 1))
    MIGRATION_VERSION=$(basename "$MIGRATION_FILE" .sql)
    
    # 检查迁移是否已应用
    ALREADY_APPLIED=$(docker exec ai_drama_postgres psql -U drama_user -d ai_drama_platform -t -c "
    SELECT COUNT(*) FROM schema_migrations WHERE version = '$MIGRATION_VERSION';
    " | xargs)
    
    if [ "$ALREADY_APPLIED" -gt 0 ]; then
        echo "⏭️  跳过: $MIGRATION_VERSION (已应用)"
        SKIPPED_MIGRATIONS=$((SKIPPED_MIGRATIONS + 1))
        continue
    fi
    
    echo ""
    echo "▶️  应用: $MIGRATION_VERSION"
    echo "----------------------------------------"
    
    # 应用迁移
    if docker exec -i ai_drama_postgres psql -U drama_user -d ai_drama_platform < "$MIGRATION_FILE" 2>&1; then
        # 记录迁移
        docker exec ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "
        INSERT INTO schema_migrations (version, description)
        VALUES ('$MIGRATION_VERSION', '$(basename "$MIGRATION_FILE")');
        " > /dev/null 2>&1
        
        echo "✅ 成功"
        APPLIED_MIGRATIONS=$((APPLIED_MIGRATIONS + 1))
    else
        echo "❌ 失败"
        echo ""
        echo "迁移应用失败，请检查上面的错误信息"
        exit 1
    fi
done

echo ""
echo "=========================================="
echo "迁移应用完成"
echo "=========================================="
echo "总迁移数: $TOTAL_MIGRATIONS"
echo "已应用: $APPLIED_MIGRATIONS"
echo "跳过: $SKIPPED_MIGRATIONS"
echo ""

if [ $APPLIED_MIGRATIONS -gt 0 ]; then
    echo "查看所有迁移记录："
    docker exec ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "
    SELECT version, applied_at FROM schema_migrations ORDER BY applied_at DESC LIMIT 10;
    "
fi

