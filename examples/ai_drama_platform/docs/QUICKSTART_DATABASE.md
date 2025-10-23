# 数据库快速启动指南

## 第一步：启动 Docker Desktop

在启动数据库之前，请确保 Docker Desktop 正在运行：

### macOS
1. 打开 **应用程序** 文件夹
2. 找到并双击 **Docker.app**
3. 等待 Docker 图标出现在菜单栏且显示为绿色

或者使用 Spotlight：
- 按 `Cmd + Space`
- 输入 "Docker"
- 回车启动

### 确认 Docker 已运行
在终端运行：
```bash
docker info
```

如果看到 Docker 信息输出，说明 Docker 已正确运行。

---

## 第二步：启动 PostgreSQL 数据库

### 方法 1: 使用便捷脚本（推荐）

```bash
cd /Users/m007/codes/veadk-python/examples/ai_drama_platform
./start_database.sh
```

脚本会自动：
- ✅ 检查 Docker 是否运行
- ✅ 创建并启动 PostgreSQL 容器
- ✅ 等待数据库就绪
- ✅ 显示连接信息

### 方法 2: 手动使用 Docker Compose

```bash
cd /Users/m007/codes/veadk-python/examples/ai_drama_platform
docker-compose up -d
```

---

## 第三步：安装 Python 依赖

```bash
cd /Users/m007/codes/veadk-python/examples/ai_drama_platform
pip install -r requirements.txt
```

这将安装：
- `psycopg2-binary` - PostgreSQL 驱动
- `sqlalchemy` - ORM 框架
- `asyncpg` - 异步 PostgreSQL 驱动
- `python-dotenv` - 环境变量管理

---

## 第四步：测试数据库连接

运行测试脚本：

```bash
python test_db_connection.py
```

### 预期输出

```
🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 
AI短剧平台 - PostgreSQL 数据库连接测试
🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 🔍 

============================================================
数据库连接信息
============================================================
主机: localhost
端口: 5432
数据库: ai_drama_platform
用户: drama_user
密码: ********************

============================================================
测试 1: psycopg2 基本连接测试
============================================================
✅ 数据库连接成功！
✅ PostgreSQL 版本: PostgreSQL 15.x on ...
✅ 当前数据库: ai_drama_platform
✅ 当前用户: drama_user

============================================================
测试 2: SQLAlchemy 连接测试
============================================================
✅ SQLAlchemy 连接成功！
✅ 服务器时间: 2025-10-18 14:53:47.123456

============================================================
测试 3: 检查数据库表结构
============================================================
✅ 找到 4 个表:
   - assets
   - messages
   - project_stages
   - projects

============================================================
测试 4: 测试基本的 CRUD 操作
============================================================
✅ 创建项目成功:
   ID: test_project_20251018_145347
   名称: 测试项目
   创建时间: 2025-10-18 14:53:47.123456
✅ 读取项目成功: 测试项目
✅ 更新项目成功: 状态 = in_progress
✅ 删除项目成功

============================================================
测试总结
============================================================
基本连接: ✅ 通过
SQLAlchemy连接: ✅ 通过
表结构检查: ✅ 通过
CRUD操作: ✅ 通过

总计: 4/4 测试通过

🎉 恭喜！所有测试都通过了！数据库配置正确。
```

---

## 常见问题排查

### ❌ Docker 未运行

**错误信息：**
```
Cannot connect to the Docker daemon at unix:///.../.docker/run/docker.sock
```

**解决方法：**
1. 启动 Docker Desktop 应用
2. 等待 Docker 完全启动（菜单栏图标变绿）
3. 重新运行启动脚本

### ❌ 端口 5432 已被占用

**错误信息：**
```
Error: port is already allocated
```

**解决方法：**
1. 检查本地是否已运行 PostgreSQL：
   ```bash
   lsof -i :5432
   ```

2. 修改 `docker-compose.yml` 中的端口映射：
   ```yaml
   ports:
     - "5433:5432"  # 改为其他端口
   ```

3. 同时创建环境变量文件 `.env`，内容：
   ```
   DATABASE_URL=postgresql://drama_user:drama_password_2024@localhost:5433/ai_drama_platform
   ```

### ❌ 容器已存在

**错误信息：**
```
Container ai_drama_postgres already exists
```

**解决方法：**
```bash
# 方法 1: 启动已存在的容器
docker start ai_drama_postgres

# 方法 2: 删除并重新创建
docker rm ai_drama_postgres
docker-compose up -d
```

### ❌ Python 依赖安装失败

**解决方法：**

在 macOS 上，如果 psycopg2 安装失败，先安装 PostgreSQL 客户端：

```bash
brew install postgresql
pip install -r requirements.txt
```

---

## 数据库管理命令

### 查看容器状态
```bash
docker-compose ps
```

### 查看日志
```bash
docker-compose logs -f postgres
```

### 停止数据库
```bash
docker-compose stop
```

### 重启数据库
```bash
docker-compose restart
```

### 进入数据库命令行
```bash
docker exec -it ai_drama_postgres psql -U drama_user -d ai_drama_platform
```

在 psql 中的常用命令：
- `\dt` - 列出所有表
- `\d projects` - 查看 projects 表结构
- `SELECT * FROM projects;` - 查询所有项目
- `\q` - 退出

### 完全清除数据库（⚠️ 会删除所有数据）
```bash
docker-compose down -v
docker-compose up -d
```

---

## 数据库连接信息

| 参数 | 值 |
|------|-----|
| **主机** | localhost |
| **端口** | 5432 |
| **数据库** | ai_drama_platform |
| **用户名** | drama_user |
| **密码** | drama_password_2024 |
| **连接字符串** | postgresql://drama_user:drama_password_2024@localhost:5432/ai_drama_platform |

---

## 下一步

数据库配置完成后，你可以：

1. **启动应用**：
   ```bash
   python app.py
   ```

2. **查看 API 文档**：
   打开浏览器访问 http://localhost:8000/docs

3. **阅读完整文档**：
   查看 `README_DATABASE.md` 了解数据库详细信息

---

## 需要帮助？

如果遇到问题：

1. 检查 Docker Desktop 是否运行
2. 查看容器日志：`docker-compose logs postgres`
3. 运行测试脚本：`python test_db_connection.py`
4. 查看详细文档：`README_DATABASE.md`

🎉 祝你使用愉快！

