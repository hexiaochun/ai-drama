# 数据库迁移脚本目录

## 说明

这个目录用于存放数据库表结构的变更脚本（migrations）。

## 命名规范

迁移脚本使用时间戳命名：
```
YYYYMMDD_HHMMSS_description.sql
```

例如：
- `20251018_150000_add_user_email.sql`
- `20251018_160000_create_comments_table.sql`

## 使用方法

### 1. 创建新的迁移脚本

当需要修改数据库结构时，创建新的迁移文件：

```bash
# 创建新迁移文件（使用当前时间戳）
./create_migration.sh "add_user_email"
```

### 2. 编写迁移 SQL

在新创建的文件中编写 SQL 语句：

```sql
-- 20251018_150000_add_user_email.sql
-- 添加用户邮箱字段

-- 添加新列
ALTER TABLE projects ADD COLUMN IF NOT EXISTS user_email VARCHAR(255);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_projects_user_email ON projects(user_email);

-- 添加注释
COMMENT ON COLUMN projects.user_email IS '项目创建者邮箱';
```

### 3. 应用迁移

```bash
# 方法 1: 手动执行单个迁移
./apply_migration.sh migrations/20251018_150000_add_user_email.sql

# 方法 2: 应用所有未执行的迁移
./apply_all_migrations.sh
```

## 迁移脚本最佳实践

### ✅ 推荐做法

1. **使用 IF EXISTS / IF NOT EXISTS**
   ```sql
   ALTER TABLE projects ADD COLUMN IF NOT EXISTS new_field VARCHAR(255);
   CREATE INDEX IF NOT EXISTS idx_name ON table(column);
   ```

2. **添加回滚说明**
   ```sql
   -- Forward migration
   ALTER TABLE projects ADD COLUMN new_field VARCHAR(255);
   
   -- To rollback, run:
   -- ALTER TABLE projects DROP COLUMN IF EXISTS new_field;
   ```

3. **分步骤执行**
   ```sql
   -- Step 1: Add column
   ALTER TABLE projects ADD COLUMN IF NOT EXISTS status VARCHAR(50);
   
   -- Step 2: Set default value
   UPDATE projects SET status = 'active' WHERE status IS NULL;
   
   -- Step 3: Add constraint
   ALTER TABLE projects ALTER COLUMN status SET NOT NULL;
   ```

4. **添加注释**
   ```sql
   COMMENT ON TABLE new_table IS '新表的说明';
   COMMENT ON COLUMN table.column IS '字段说明';
   ```

### ❌ 避免的做法

1. ❌ 直接修改 `init_db.sql`（除非完全重建数据库）
2. ❌ 删除已执行的迁移文件
3. ❌ 在生产环境使用 `DROP TABLE` 而不备份
4. ❌ 忘记测试迁移脚本

## 示例

### 添加新字段
```sql
-- 20251018_150000_add_project_description.sql
ALTER TABLE projects ADD COLUMN IF NOT EXISTS description TEXT;
COMMENT ON COLUMN projects.description IS '项目详细描述';
```

### 创建新表
```sql
-- 20251018_160000_create_tags_table.sql
CREATE TABLE IF NOT EXISTS tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tags_name ON tags(name);
COMMENT ON TABLE tags IS '标签表';
```

### 添加外键
```sql
-- 20251018_170000_add_project_tags_relation.sql
CREATE TABLE IF NOT EXISTS project_tags (
    project_id VARCHAR(255) REFERENCES projects(id) ON DELETE CASCADE,
    tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (project_id, tag_id)
);

CREATE INDEX IF NOT EXISTS idx_project_tags_project ON project_tags(project_id);
CREATE INDEX IF NOT EXISTS idx_project_tags_tag ON project_tags(tag_id);
```

## 迁移记录表

系统会自动创建 `schema_migrations` 表来追踪已执行的迁移：

```sql
CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(255) PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 常用命令

```bash
# 查看已应用的迁移
psql -U drama_user -d ai_drama_platform -c "SELECT * FROM schema_migrations ORDER BY applied_at;"

# 查看数据库表结构
psql -U drama_user -d ai_drama_platform -c "\dt"

# 查看特定表结构
psql -U drama_user -d ai_drama_platform -c "\d projects"

# 备份数据库
docker exec ai_drama_postgres pg_dump -U drama_user ai_drama_platform > backup_$(date +%Y%m%d).sql

# 恢复数据库
docker exec -i ai_drama_postgres psql -U drama_user ai_drama_platform < backup_20251018.sql
```

