# AI短剧平台 - 数据库配置指南

## 概述

本项目使用 PostgreSQL 作为主数据库，用于存储项目元数据、对话历史和生成的资产信息。

## 快速开始

### 1. 启动 PostgreSQL 数据库

使用 Docker Compose 启动本地 PostgreSQL 实例：

```bash
# 在 ai_drama_platform 目录下执行
docker-compose up -d
```

这将启动一个 PostgreSQL 15 容器，配置如下：
- **容器名称**: `ai_drama_postgres`
- **端口**: 5432
- **数据库名**: `ai_drama_platform`
- **用户名**: `drama_user`
- **密码**: `drama_password_2024`

### 2. 验证数据库启动

检查容器状态：

```bash
docker-compose ps
```

查看容器日志：

```bash
docker-compose logs postgres
```

### 3. 配置环境变量

项目已包含 `.env` 文件，其中配置了数据库连接字符串：

```
DATABASE_URL=postgresql://drama_user:drama_password_2024@localhost:5432/ai_drama_platform
```

如需修改，请编辑 `.env` 文件。

### 4. 安装 Python 依赖

确保安装了数据库相关的 Python 包：

```bash
pip install psycopg2-binary sqlalchemy asyncpg python-dotenv
```

或者安装整个项目依赖：

```bash
pip install -r requirements.txt
```

### 5. 测试数据库连接

运行测试脚本验证数据库连接：

```bash
python test_db_connection.py
```

测试脚本会执行以下检查：
- ✅ psycopg2 基本连接
- ✅ SQLAlchemy 连接
- ✅ 数据库表结构
- ✅ CRUD 操作测试

## 数据库结构

数据库会在容器启动时自动初始化，包含以下表：

### 1. `projects` - 项目主表

存储项目的基本信息。

| 字段 | 类型 | 说明 |
|------|------|------|
| id | VARCHAR(255) | 项目唯一标识（主键） |
| name | VARCHAR(255) | 项目名称 |
| novel_text | TEXT | 小说内容 |
| status | VARCHAR(50) | 项目状态 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |
| completed_at | TIMESTAMP | 完成时间 |
| metadata | JSONB | 额外元数据 |

### 2. `project_stages` - 项目阶段表

存储项目各个制作阶段的数据。

| 字段 | 类型 | 说明 |
|------|------|------|
| id | SERIAL | 自增主键 |
| project_id | VARCHAR(255) | 关联项目ID |
| stage_name | VARCHAR(50) | 阶段名称（art_style, character, storyboard, scene） |
| status | VARCHAR(50) | 阶段状态 |
| data | JSONB | 阶段数据 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### 3. `messages` - 消息历史表

存储对话消息历史。

| 字段 | 类型 | 说明 |
|------|------|------|
| id | SERIAL | 自增主键 |
| project_id | VARCHAR(255) | 关联项目ID |
| stage_name | VARCHAR(50) | 所属阶段 |
| role | VARCHAR(20) | 角色（user/assistant） |
| content | TEXT | 消息内容 |
| metadata | JSONB | 额外元数据 |
| created_at | TIMESTAMP | 创建时间 |

### 4. `assets` - 资产表

存储生成的图片、视频等资产信息。

| 字段 | 类型 | 说明 |
|------|------|------|
| id | SERIAL | 自增主键 |
| project_id | VARCHAR(255) | 关联项目ID |
| stage_name | VARCHAR(50) | 所属阶段 |
| asset_type | VARCHAR(50) | 资产类型（image/video/text） |
| asset_url | TEXT | 资产URL |
| asset_data | JSONB | 资产数据 |
| created_at | TIMESTAMP | 创建时间 |
| metadata | JSONB | 额外元数据 |

## Docker Compose 命令

### 启动服务
```bash
docker-compose up -d
```

### 停止服务
```bash
docker-compose stop
```

### 停止并删除容器
```bash
docker-compose down
```

### 停止并删除容器和数据卷（⚠️ 会删除所有数据）
```bash
docker-compose down -v
```

### 查看日志
```bash
docker-compose logs -f postgres
```

### 重启服务
```bash
docker-compose restart
```

## 直接连接数据库

### 使用 Docker 命令行
```bash
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform
```

### 使用 psql 客户端
```bash
psql postgresql://drama_user:drama_password_2024@localhost:5432/ai_drama_platform
```

### 使用图形化工具

推荐使用以下工具连接数据库：
- **DBeaver** (免费，跨平台)
- **pgAdmin** (免费，PostgreSQL 官方)
- **DataGrip** (付费，功能强大)
- **TablePlus** (付费/免费版，界面友好)

连接参数：
- Host: `localhost`
- Port: `5432`
- Database: `ai_drama_platform`
- Username: `drama_user`
- Password: `drama_password_2024`

## 常见问题

### 1. 端口 5432 已被占用

如果你本地已经运行了 PostgreSQL，可以修改 `docker-compose.yml` 中的端口映射：

```yaml
ports:
  - "5433:5432"  # 改为 5433 或其他可用端口
```

同时更新 `.env` 文件中的 `DATABASE_URL`：
```
DATABASE_URL=postgresql://drama_user:drama_password_2024@localhost:5433/ai_drama_platform
```

### 2. 容器无法启动

检查 Docker 服务是否运行：
```bash
docker ps
```

查看详细错误信息：
```bash
docker-compose logs postgres
```

### 3. 数据库连接超时

确认容器健康状态：
```bash
docker-compose ps
```

等待容器完全启动（通常需要几秒钟）。

### 4. 重置数据库

如需完全重置数据库：

```bash
# 停止并删除容器和数据卷
docker-compose down -v

# 重新启动
docker-compose up -d
```

## 生产环境建议

在生产环境中，建议：

1. **修改默认密码**: 在 `docker-compose.yml` 和 `.env` 中使用强密码
2. **使用环境变量**: 不要在配置文件中硬编码敏感信息
3. **配置备份**: 定期备份 PostgreSQL 数据
4. **使用专用服务器**: 不要使用 Docker Compose，使用专门的数据库服务
5. **启用 SSL**: 配置 PostgreSQL SSL 连接
6. **监控和日志**: 配置数据库监控和日志收集

## 备份和恢复

### 备份数据库
```bash
docker exec ai_drama_postgres pg_dump -U drama_user ai_drama_platform > backup_$(date +%Y%m%d_%H%M%S).sql
```

### 恢复数据库
```bash
docker exec -i ai_drama_postgres psql -U drama_user ai_drama_platform < backup_20250101_120000.sql
```

## 更多资源

- [PostgreSQL 官方文档](https://www.postgresql.org/docs/)
- [Docker Compose 文档](https://docs.docker.com/compose/)
- [SQLAlchemy 文档](https://docs.sqlalchemy.org/)
- [psycopg2 文档](https://www.psycopg.org/docs/)

