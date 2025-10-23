#!/bin/bash
# 创建新的数据库迁移脚本

set -e

if [ -z "$1" ]; then
    echo "用法: ./create_migration.sh <migration_name>"
    echo "示例: ./create_migration.sh add_user_email"
    exit 1
fi

MIGRATION_NAME=$1
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
MIGRATION_FILE="../database/migrations/${TIMESTAMP}_${MIGRATION_NAME}.sql"

# 创建 migrations 目录（如果不存在）
mkdir -p ../database/migrations

# 创建迁移文件模板
cat > "$MIGRATION_FILE" << EOF
-- ${TIMESTAMP}_${MIGRATION_NAME}.sql
-- 描述: ${MIGRATION_NAME}
-- 创建时间: $(date '+%Y-%m-%d %H:%M:%S')

-- ========================================
-- 前向迁移（Forward Migration）
-- ========================================

-- 在这里编写你的 SQL 语句
-- 示例：
-- ALTER TABLE projects ADD COLUMN IF NOT EXISTS new_field VARCHAR(255);
-- CREATE INDEX IF NOT EXISTS idx_projects_new_field ON projects(new_field);



-- ========================================
-- 回滚说明（Rollback Instructions）
-- ========================================
-- 如需回滚此迁移，执行以下命令：
-- 
-- ALTER TABLE projects DROP COLUMN IF EXISTS new_field;
-- DROP INDEX IF EXISTS idx_projects_new_field;
EOF

echo "✅ 迁移文件已创建: $MIGRATION_FILE"
echo ""
echo "下一步："
echo "1. 编辑文件: $MIGRATION_FILE"
echo "2. 应用迁移: ./apply_migration.sh $MIGRATION_FILE"
echo ""

