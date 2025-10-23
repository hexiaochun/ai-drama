# 数据库迁移完整指南

## ❓ 你的问题：数据库表修改后是自动创建还是需要手动更新？

### 答案：**需要手动更新** ⚠️

---

## 📚 详细说明

### 首次创建（自动）
`init_db.sql` 只在 Docker 容器**首次启动时自动执行一次**：
```bash
docker-compose up -d  # 第一次运行会自动执行 init_db.sql
```

### 后续修改（手动）
如果修改了数据库表结构，**不会自动应用到已存在的数据库**！

---

## 🔧 三种更新方法

### 方法 1: 完全重建（开发环境）⚠️ 会删除所有数据

```bash
cd /Users/m007/codes/veadk-python/examples/ai_drama_platform

# 停止并删除容器和数据
docker-compose down -v

# 重新启动（会重新执行 init_db.sql）
docker-compose up -d
```

**优点**：简单直接  
**缺点**：会丢失所有数据  
**适用**：开发初期，测试数据不重要时

---

### 方法 2: 手动执行 SQL（临时修改）

```bash
# 进入数据库命令行
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform

# 然后执行 SQL 命令，例如：
ALTER TABLE projects ADD COLUMN description TEXT;
CREATE INDEX idx_projects_description ON projects(description);
\q  # 退出
```

**优点**：保留数据，快速  
**缺点**：没有版本记录，团队难以同步  
**适用**：临时测试，快速修改

---

### 方法 3: 使用迁移脚本（推荐）✅

这是**最佳实践**，我已经为你创建了完整的迁移管理系统！

#### 步骤 1: 创建迁移文件

```bash
cd /Users/m007/codes/veadk-python/examples/ai_drama_platform

# 创建新迁移（会自动生成时间戳）
./create_migration.sh add_project_description
```

会生成类似文件：`migrations/20251018_150000_add_project_description.sql`

#### 步骤 2: 编辑迁移文件

```sql
-- migrations/20251018_150000_add_project_description.sql
-- 描述: 添加项目描述字段

-- ========================================
-- 前向迁移
-- ========================================

-- 添加新字段
ALTER TABLE projects ADD COLUMN IF NOT EXISTS description TEXT;

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_projects_description ON projects(description);

-- 添加注释
COMMENT ON COLUMN projects.description IS '项目详细描述';

-- ========================================
-- 回滚说明
-- ========================================
-- 如需回滚：
-- DROP INDEX IF EXISTS idx_projects_description;
-- ALTER TABLE projects DROP COLUMN IF EXISTS description;
```

#### 步骤 3: 应用迁移

```bash
# 应用单个迁移
./apply_migration.sh migrations/20251018_150000_add_project_description.sql

# 或应用所有未执行的迁移
./apply_all_migrations.sh
```

**优点**：
- ✅ 保留所有数据
- ✅ 版本控制，可追踪
- ✅ 团队成员可同步
- ✅ 可重复执行
- ✅ 有回滚说明

**适用**：生产环境，团队协作

---

## 📋 迁移脚本使用示例

### 示例 1: 添加新字段

```bash
# 1. 创建迁移
./create_migration.sh add_user_email

# 2. 编辑 migrations/20251018_150000_add_user_email.sql
# 添加 SQL：
# ALTER TABLE projects ADD COLUMN IF NOT EXISTS user_email VARCHAR(255);

# 3. 应用迁移
./apply_migration.sh migrations/20251018_150000_add_user_email.sql
```

### 示例 2: 创建新表

```bash
# 1. 创建迁移
./create_migration.sh create_tags_table

# 2. 编辑迁移文件
# 3. 应用迁移
./apply_migration.sh migrations/20251018_160000_create_tags_table.sql
```

### 示例 3: 批量应用迁移

```bash
# 假设有多个未应用的迁移文件
# migrations/20251018_150000_add_user_email.sql
# migrations/20251018_160000_create_tags_table.sql
# migrations/20251018_170000_add_foreign_keys.sql

# 一键应用所有
./apply_all_migrations.sh
```

---

## 🗂️ 迁移管理文件说明

项目中新增了以下文件：

```
ai_drama_platform/
├── migrations/                          ← 迁移脚本目录
│   ├── README.md                        ← 迁移说明文档
│   ├── .gitkeep                         ← Git 追踪
│   └── example_*.sql.disabled           ← 示例文件
├── create_migration.sh                  ← 创建迁移脚本
├── apply_migration.sh                   ← 应用单个迁移
├── apply_all_migrations.sh              ← 应用所有迁移
└── DATABASE_MIGRATION_GUIDE.md          ← 本文档
```

---

## 🎯 迁移最佳实践

### ✅ 推荐做法

1. **使用 IF EXISTS / IF NOT EXISTS**
   ```sql
   ALTER TABLE projects ADD COLUMN IF NOT EXISTS new_field VARCHAR(255);
   CREATE INDEX IF NOT EXISTS idx_name ON table(column);
   DROP TABLE IF EXISTS old_table;
   ```

2. **先测试再应用**
   ```bash
   # 在本地数据库测试
   ./apply_migration.sh migrations/xxx.sql
   
   # 确认无误后，提交到 git
   git add migrations/xxx.sql
   git commit -m "Add migration: xxx"
   ```

3. **添加详细的注释**
   ```sql
   -- 为什么需要这个字段
   -- 对现有数据的影响
   ALTER TABLE projects ADD COLUMN status VARCHAR(50);
   ```

4. **保留回滚说明**
   ```sql
   -- 回滚命令：
   -- ALTER TABLE projects DROP COLUMN status;
   ```

5. **分步骤执行复杂迁移**
   ```sql
   -- Step 1: 添加字段（允许 NULL）
   ALTER TABLE projects ADD COLUMN status VARCHAR(50);
   
   -- Step 2: 设置默认值
   UPDATE projects SET status = 'active' WHERE status IS NULL;
   
   -- Step 3: 添加非空约束
   ALTER TABLE projects ALTER COLUMN status SET NOT NULL;
   ```

### ❌ 避免的做法

1. ❌ 直接修改 `init_db.sql`（除非重建整个数据库）
2. ❌ 删除已执行的迁移文件
3. ❌ 在生产环境直接执行 `DROP TABLE`
4. ❌ 不测试迁移脚本就直接应用
5. ❌ 忘记通知团队成员应用迁移

---

## 📊 迁移状态查询

### 查看所有已应用的迁移

```bash
cd /Users/m007/codes/veadk-python/examples/ai_drama_platform

docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "
SELECT version, applied_at 
FROM schema_migrations 
ORDER BY applied_at DESC;
"
```

### 查看数据库表结构

```bash
# 列出所有表
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "\dt"

# 查看特定表结构
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "\d projects"

# 查看所有索引
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "\di"
```

---

## 🔄 常见场景处理

### 场景 1: 本地开发，测试新表结构

```bash
# 方法 A: 重建数据库（快速，但丢失数据）
docker-compose down -v
docker-compose up -d

# 方法 B: 创建迁移（推荐）
./create_migration.sh test_new_feature
# 编辑迁移文件
./apply_migration.sh migrations/xxx.sql
```

### 场景 2: 团队协作，同步表结构

```bash
# 拉取最新代码
git pull

# 应用所有新的迁移
cd examples/ai_drama_platform
./apply_all_migrations.sh
```

### 场景 3: 生产环境更新表结构

```bash
# 1. 在开发环境测试迁移
./apply_migration.sh migrations/xxx.sql

# 2. 备份生产数据库
docker exec ai_drama_postgres pg_dump -U drama_user ai_drama_platform > backup_$(date +%Y%m%d).sql

# 3. 在生产环境应用迁移
./apply_migration.sh migrations/xxx.sql

# 4. 验证结果
python test_db_connection.py
```

### 场景 4: 迁移失败，需要回滚

```bash
# 1. 查看迁移文件中的回滚说明
cat migrations/xxx.sql

# 2. 手动执行回滚 SQL
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform
# 执行回滚命令

# 3. 从迁移记录中删除
DELETE FROM schema_migrations WHERE version = 'xxx';
```

---

## 🎓 总结

| 方法 | 保留数据 | 版本控制 | 团队同步 | 推荐场景 |
|------|---------|---------|---------|----------|
| 重建数据库 | ❌ | ❌ | ❌ | 开发初期 |
| 手动执行SQL | ✅ | ❌ | ❌ | 临时测试 |
| **迁移脚本** | ✅ | ✅ | ✅ | **生产环境** |

**最佳实践**：使用迁移脚本！

---

## 📞 快速命令参考

```bash
# 创建新迁移
./create_migration.sh <name>

# 应用单个迁移
./apply_migration.sh migrations/xxx.sql

# 应用所有迁移
./apply_all_migrations.sh

# 查看迁移记录
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "SELECT * FROM schema_migrations;"

# 查看表结构
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform -c "\d projects"

# 备份数据库
docker exec ai_drama_postgres pg_dump -U drama_user ai_drama_platform > backup.sql

# 恢复数据库
docker exec -i ai_drama_postgres psql -U drama_user ai_drama_platform < backup.sql
```

---

## 💡 还有问题？

- 查看 `migrations/README.md` - 详细的迁移文档
- 查看 `README_DATABASE.md` - 完整的数据库文档
- 查看示例文件：`migrations/example_*.sql.disabled`

希望这个迁移系统能帮助你更好地管理数据库表结构变更！🎉

