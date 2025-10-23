# 🚀 PostgreSQL 数据库 - 快速启动

## 三步启动数据库

### 1️⃣ 启动 Docker Desktop
打开 Docker Desktop 应用，等待图标变绿。

### 2️⃣ 启动数据库
```bash
cd /Users/m007/codes/veadk-python/examples/ai_drama_platform
./start_database.sh
```

### 3️⃣ 测试连接
```bash
python test_db_connection.py
```

看到 `4/4 测试通过` 就成功了！🎉

---

## 📖 详细文档

遇到问题？查看：
- [快速启动指南](QUICKSTART_DATABASE.md) - 详细的启动步骤
- [数据库完整文档](README_DATABASE.md) - 深入了解数据库
- [配置完成总结](DATABASE_SETUP_COMPLETE.md) - 所有配置的总结

---

## 💡 提示

**首次使用**：
1. 确保 Docker Desktop 正在运行
2. 运行启动脚本会自动拉取镜像（需要几分钟）
3. 数据库启动后会自动初始化表结构

**已经启动过**：
- 数据会保存在 Docker 卷中，不会丢失
- 重启电脑后，只需再次运行启动脚本即可

**需要重置**：
```bash
docker-compose down -v  # ⚠️ 删除所有数据
docker-compose up -d    # 重新启动
```

