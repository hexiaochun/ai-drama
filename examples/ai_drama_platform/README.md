# 🎬 AI短剧制作平台

基于 VeADK 的 AI 短剧自动化制作平台，支持从小说到短剧的全流程自动化制作。

## ✨ 功能特点

### 四大制作阶段

1. **🎨 美术风格分析**
   - 自动分析小说时代背景（古代/现代/未来/奇幻）
   - 提取氛围特点（暗黑/温馨/激烈/浪漫/悬疑）
   - 生成美术风格参考图
   - 支持多轮对话修改风格

2. **👤 角色设计**
   - 从小说中提取主要角色信息
   - 设计角色视觉形象
   - 生成角色设定图（多角度）
   - 支持按需修改角色外貌和服装

3. **📝 分镜脚本制作**
   - 智能拆分小说情节为场景
   - 生成详细的分镜描述
   - 包含镜头类型、角色动作、环境、光线等
   - 支持调整场景顺序和内容

4. **🖼️ 场景分镜绘制**
   - 根据分镜脚本生成场景草图
   - 确保角色形象和美术风格统一
   - 支持精细化调整每个场景
   - 生成高质量的分镜图

### 核心特性

- ✅ **多轮交互修改**：每个阶段支持无限次修改对话
- ✅ **阶段化制作**：按流程逐步完成，可随时回溯
- ✅ **效果实时预览**：生成的图片即时展示
- ✅ **数据持久化**：项目数据和对话历史完整保存
- ✅ **导出功能**：一键导出所有资产
- ✅ **专业AI导演**：由多个专业Agent协同工作

## 🚀 快速开始

### 环境要求

- Python 3.10+
- VeADK
- FastAPI
- Docker & Docker Compose（用于数据库）
- 火山引擎 ARK API Key
- TOS 对象存储（可选）

### 安装步骤

1. **安装 VeADK**
```bash
cd /path/to/veadk-python
pip install -e .
```

2. **安装依赖**
```bash
cd examples/ai_drama_platform
pip install -r requirements.txt
```

3. **启动 PostgreSQL 数据库**

**重要：必须先启动 Docker Desktop！**

```bash
# 使用便捷脚本（推荐）
./scripts/start_database.sh

# 或手动启动
docker-compose -f database/docker-compose.yml up -d
```

详细说明请查看：[数据库快速启动指南](docs/QUICKSTART_DATABASE.md)

4. **配置环境变量**

环境变量已自动配置在 `.env` 文件中，如需修改可编辑：
```bash
# 数据库配置（已自动配置）
DATABASE_URL=postgresql://drama_user:drama_password_2024@localhost:5432/ai_drama_platform

# 模型配置在 configs/config.yaml 中
# TOS配置在 configs/config.yaml 中
```

5. **测试数据库连接**
```bash
python tests/test_db_connection.py
```

预期看到 4/4 测试通过。

6. **启动服务**

**方式1：使用 veadk web 命令（推荐）**
```bash
veadk web
# 或
adk web
```

**方式2：直接运行 FastAPI**
```bash
python src/app.py
```

**方式3：使用启动脚本**
```bash
./scripts/run.sh
```

服务将在 `http://localhost:8000` 启动。

7. **访问前端**

打开浏览器访问：
- Web UI：http://localhost:8000 （使用 veadk web 启动时）
- API文档：http://localhost:8000/docs
- 前端页面：`frontend/index.html` （用浏览器直接打开）

## 📖 使用指南

### 方式一：通过前端界面

1. 打开 `frontend/index.html`
2. 上传小说文件或直接粘贴内容
3. 输入项目名称，点击"开始制作"
4. 按照AI导演的引导完成各个阶段
5. 在每个阶段可以多轮对话修改
6. 满意后点击"确认进入下一阶段"

### 方式二：通过API

详细API文档见：http://localhost:8000/docs

**创建项目**
```bash
curl -X POST "http://localhost:8000/api/projects/create" \
  -H "Content-Type: application/json" \
  -d '{"project_name": "我的短剧", "novel_text": "小说内容..."}'
```

**开始制作**
```bash
curl -X POST "http://localhost:8000/api/projects/{project_id}/start"
```

**发送消息（修改）**
```bash
curl -X POST "http://localhost:8000/api/projects/{project_id}/message" \
  -H "Content-Type: application/json" \
  -d '{"project_id": "xxx", "stage": "art_style", "message": "请把风格改成赛博朋克"}'
```

**确认阶段**
```bash
curl -X POST "http://localhost:8000/api/projects/{project_id}/stage/art_style/confirm"
```

### 方式三：通过Python代码

```python
import asyncio
from veadk import Runner
from veadk.agent_builder import AgentBuilder
from veadk.memory.short_term_memory import ShortTermMemory

# 加载导演Agent
agent_builder = AgentBuilder()
director = agent_builder.build(path="agents/director_agent.yaml")

# 创建Runner
memory = ShortTermMemory(backend="local")
runner = Runner(
    agent=director,
    short_term_memory=memory,
    app_name="ai_drama_platform"
)

# 开始制作
async def main():
    # 第一阶段：美术风格
    response = await runner.run(
        messages="我要制作短剧，小说内容是：...",
        session_id="demo_art_style"
    )
    print(response)
    
    # 修改风格
    response = await runner.run(
        messages="请改成赛博朋克风格",
        session_id="demo_art_style"
    )
    print(response)

asyncio.run(main())
```

## 🏗️ 项目架构

```
ai_drama_platform/
├── agent.py                 # 🚪 Agent 入口（用于 veadk web）
├── src/                     # 💻 核心源代码
│   ├── app.py              # FastAPI应用
│   ├── agent_impl.py       # Agent 实现
│   ├── project_manager.py  # 项目管理器
│   └── example.py          # 使用示例
├── configs/                 # ⚙️ 配置文件
│   ├── config.yaml         # 系统配置
│   ├── root_agent.yaml     # 根Agent配置
│   └── env.example         # 环境变量示例
├── agents/                  # 🤖 Agent配置
│   └── director_agent.yaml # 导演Agent（包含4个子Agent）
├── tools/                   # 🔧 工具模块
│   ├── novel_analyzer.py   # 小说分析
│   ├── character_designer.py # 角色设计
│   └── storyboard_generator.py # 分镜生成
├── database/                # 🗄️ 数据库相关
│   ├── docker-compose.yml  # Docker配置
│   ├── init_db.sql         # 初始化脚本
│   └── migrations/         # 数据库迁移
├── scripts/                 # 📜 Shell脚本
│   ├── start_database.sh   # 启动数据库
│   ├── run.sh              # 启动服务
│   └── apply_migration.sh  # 应用迁移
├── tests/                   # 🧪 测试文件
│   ├── test_agent.py       # Agent测试
│   └── test_db_connection.py # 数据库连接测试
├── docs/                    # 📚 文档
│   ├── ARCHITECTURE.md     # 架构说明
│   ├── DATABASE_*.md       # 数据库文档
│   └── ...
├── frontend/                # 🎨 前端界面
│   ├── index.html
│   └── app.js
├── README.md                # 主文档
└── requirements.txt         # 依赖列表
```

### 核心组件

**1. Director Agent（导演Agent）**
- 类型：SequentialAgent
- 职责：协调整个制作流程，管理子Agent
- 包含4个专业子Agent

**2. 子Agents**
- Art Style Agent：美术风格分析专家
- Character Design Agent：角色设计专家
- Storyboard Agent：分镜脚本专家
- Scene Generation Agent：场景绘制专家

**3. 工具模块**
- `novel_analyzer`：分析小说提取风格关键词
- `character_designer`：生成角色提示词
- `storyboard_generator`：生成分镜描述和提示词

**4. 数据存储**
- PostgreSQL：项目元数据、会话历史
- TOS：生成的图片和视频
- Viking DB：长期记忆（跨阶段数据）

## 📊 数据流转

```
用户上传小说
    ↓
美术风格分析 → 生成风格参考图 → TOS存储
    ↓
角色设计 → 读取风格信息 → 生成角色图 → TOS存储
    ↓
分镜脚本 → 读取风格和角色 → 生成分镜描述
    ↓
场景绘制 → 读取所有信息 → 生成场景图 → TOS存储
    ↓
导出所有资产
```

## 🎯 高级功能

### 自定义工具

可以在 `tools/` 目录添加自定义工具：

```python
# tools/my_tool.py
async def my_custom_tool(input_data: str) -> dict:
    """自定义工具"""
    # 实现你的逻辑
    return {"result": "..."}
```

然后在Agent配置中引用：
```yaml
tools:
  - name: tools.my_tool.my_custom_tool
```

### 集成其他模型

修改 `config.yaml` 中的模型配置：
```yaml
model:
  agent:
    provider: openai  # 或其他提供商
    name: your-model-name
    api_base: https://your-api-endpoint
    api_key: ${YOUR_API_KEY}
```

### 数据库持久化

要启用数据库持久化，配置PostgreSQL：
```yaml
database:
  postgres:
    url: postgresql://user:pass@localhost/ai_drama
```

并在代码中使用：
```python
memory = ShortTermMemory(backend="database", db_url="...")
```

## 🔧 配置说明

### configs/config.yaml 主要配置项

- `model`: 模型配置（对话、图像、视频）
- `database`: 存储配置（TOS、PostgreSQL）
- `memory`: 记忆配置（短期、长期）
- `tracing`: 追踪配置（APMPlus）
- `platform`: 平台参数（场景数量、时长等）

### Agent配置

每个Agent可以配置：
- `type`: Agent类型（Agent/SequentialAgent/ParallelAgent/LoopAgent）
- `name`: Agent名称
- `description`: Agent描述
- `instruction`: Agent指令
- `tools`: Agent可用的工具
- `sub_agents`: 子Agent列表

## 🐛 故障排除

### 常见问题

**1. 图像生成失败**
- 检查 `MODEL_AGENT_API_KEY` 是否正确
- 确认模型名称是否正确
- 查看日志了解具体错误

**2. TOS上传失败**
- 检查TOS配置是否正确
- 确认有足够的存储空间
- 验证AK/SK权限

**3. Agent没有按预期工作**
- 检查Agent配置文件语法
- 查看工具是否正确导入
- 启用追踪功能查看执行轨迹

### 日志查看

启用详细日志：
```yaml
logging:
  level: DEBUG
```

查看追踪数据：
```python
runner.save_tracing_file(session_id="xxx")
```

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

Apache 2.0 License

## 🔗 相关链接

- [VeADK文档](https://volcengine.github.io/veadk-python/)
- [火山引擎ARK](https://www.volcengine.com/product/ark)
- [Doubao模型](https://www.volcengine.com/product/doubao)

---

Made with ❤️ using VeADK

