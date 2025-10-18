# 🏗️ AI短剧平台架构详解

本文档详细说明AI短剧平台的技术架构和实现细节。

## 总体架构

```
┌─────────────────────────────────────────────────────────┐
│                    用户界面层                            │
│  ┌──────────────┐    ┌──────────────┐                  │
│  │  Web前端     │    │  API接口     │                  │
│  │  (HTML/JS)   │◄──►│  (FastAPI)   │                  │
│  └──────────────┘    └──────────────┘                  │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                   会话管理层                             │
│  ┌──────────────┐    ┌──────────────┐                  │
│  │   Runner     │    │ ShortTerm    │                  │
│  │   管理器     │◄──►│   Memory     │                  │
│  └──────────────┘    └──────────────┘                  │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                 Agent编排层                              │
│         ┌────────────────────┐                          │
│         │  Director Agent    │                          │
│         │  (SequentialAgent) │                          │
│         └────────┬───────────┘                          │
│                  │                                       │
│    ┌─────────────┼──────────────┬────────────┐         │
│    │             │              │            │         │
│ ┌──▼──┐      ┌──▼──┐       ┌──▼──┐     ┌──▼──┐      │
│ │美术 │      │角色 │       │分镜 │     │场景 │      │
│ │风格 │      │设计 │       │脚本 │     │绘制 │      │
│ │Agent│      │Agent│       │Agent│     │Agent│      │
│ └─────┘      └─────┘       └─────┘     └─────┘      │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                   工具层                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ 小说分析     │  │ 角色设计     │  │ 分镜生成     │ │
│  │ novel_       │  │ character_   │  │ storyboard_  │ │
│  │ analyzer     │  │ designer     │  │ generator    │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│  ┌──────────────┐  ┌──────────────┐                    │
│  │ 图像生成     │  │ 图像编辑     │                    │
│  │ image_       │  │ image_       │                    │
│  │ generate     │  │ edit         │                    │
│  └──────────────┘  └──────────────┘                    │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                 数据存储层                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │  PostgreSQL  │  │  TOS对象存储 │  │  Viking DB   │ │
│  │  (元数据)    │  │  (媒体资源)  │  │  (向量存储)  │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
```

## 核心组件详解

### 1. Director Agent（导演Agent）

**类型**: `SequentialAgent`

**职责**:
- 作为顶层编排Agent，控制整个制作流程
- 管理4个子Agent的顺序执行
- 处理用户的对话输入
- 协调各阶段之间的数据传递

**配置位置**: `agents/director_agent.yaml`

**关键特性**:
- 使用 `SequentialAgent` 确保阶段顺序执行
- 通过 `sub_agents` 组织4个专业Agent
- 支持多轮对话修改
- 维护上下文连贯性

### 2. 四大专业Agent

#### 2.1 Art Style Agent（美术风格分析）

**输入**: 小说文本

**处理流程**:
1. 分析小说时代背景（古代/现代/未来/奇幻）
2. 识别氛围特点（暗黑/温馨/激烈/浪漫）
3. 提取美术风格关键词
4. 调用 `image_generate` 生成风格参考图

**输出**: 
- 风格描述文档
- 2-3张风格参考图（存储到TOS）
- 风格关键词列表（传递给后续阶段）

#### 2.2 Character Design Agent（角色设计）

**输入**: 
- 小说文本
- 美术风格信息（从上一阶段获取）

**处理流程**:
1. 使用 `character_designer.extract_characters` 提取角色
2. 为每个角色生成详细设定
3. 使用 `character_designer.generate_character_prompt` 生成提示词
4. 调用 `image_generate` 生成角色设定图

**输出**:
- 角色列表和详细设定
- 每个角色的多角度图片
- 角色信息（传递给分镜阶段）

#### 2.3 Storyboard Agent（分镜脚本）

**输入**:
- 小说文本
- 美术风格
- 角色信息

**处理流程**:
1. 使用 `storyboard_generator.split_scenes` 拆分场景
2. 为每个场景生成详细描述
3. 标注镜头类型、角色、动作、环境等
4. 生成结构化的分镜脚本

**输出**:
- 完整的分镜脚本文档
- 每个场景的详细描述
- 分镜信息（传递给场景生成）

#### 2.4 Scene Generation Agent（场景绘制）

**输入**:
- 分镜脚本
- 美术风格
- 角色设定

**处理流程**:
1. 逐个场景生成
2. 使用 `storyboard_generator.compose_scene_prompt` 组合提示词
3. 调用 `image_generate` 生成场景图
4. 必要时使用 `image_edit` 修改细节

**输出**:
- 所有场景的分镜图
- 场景编号和描述

### 3. 数据流转机制

#### 阶段间数据传递

使用 **LongTermMemory** 实现跨阶段数据共享：

```python
# 在Art Style Agent完成后
await long_term_memory.add_session_to_memory(session)

# 在Character Agent开始时
# LongTermMemory会自动加载相关上下文
```

#### ToolContext.state

在Agent内部通过 `ToolContext.state` 传递临时数据：

```python
# image_generate工具中
tool_context.state[f"{image_name}_url"] = image_url

# 后续工具可以访问
image_url = tool_context.state.get(f"{image_name}_url")
```

### 4. 存储架构

#### PostgreSQL（结构化数据）

**表结构**:

```sql
-- 项目表
projects (
    id UUID PRIMARY KEY,
    name VARCHAR,
    novel_text TEXT,
    current_stage VARCHAR,
    status VARCHAR,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

-- 会话表（Google ADK Session）
sessions (
    id VARCHAR PRIMARY KEY,
    app_name VARCHAR,
    user_id VARCHAR,
    messages JSONB,
    created_at TIMESTAMP
)

-- 阶段数据表
project_stages (
    project_id UUID,
    stage_name VARCHAR,
    status VARCHAR,
    data JSONB,
    revision_count INT
)

-- 资产表
assets (
    id SERIAL PRIMARY KEY,
    project_id UUID,
    asset_type VARCHAR,
    url TEXT,
    metadata JSONB
)
```

#### TOS对象存储（媒体资源）

**目录结构**:
```
{bucket}/ai_drama_platform/
├── {project_id}/
│   ├── novels/
│   │   └── original.txt
│   ├── art_style/
│   │   ├── style_ref_1.png
│   │   └── style_ref_2.png
│   ├── characters/
│   │   ├── {character_name}_front.png
│   │   └── {character_name}_side.png
│   └── scenes/
│       ├── scene_001.png
│       ├── scene_002.png
│       └── ...
```

**访问方式**:
- 使用签名URL（时效性）
- 通过VeTOS集成自动上传

#### Viking DB（向量存储）

**用途**:
- 语义化搜索角色信息
- 跨项目知识复用
- 风格相似度匹配

**数据格式**:
```json
{
    "collection": "ai_drama_characters",
    "vector": [0.1, 0.2, ...],
    "metadata": {
        "project_id": "xxx",
        "character_name": "李明",
        "description": "..."
    }
}
```

## API设计

### RESTful API端点

```
POST   /api/projects/create              创建项目
GET    /api/projects                     列出项目
GET    /api/projects/{id}                获取项目详情
DELETE /api/projects/{id}                删除项目

POST   /api/projects/{id}/upload-novel   上传小说
POST   /api/projects/{id}/start          开始制作
POST   /api/projects/{id}/message        发送消息
POST   /api/projects/{id}/stage/{stage}/confirm  确认阶段

GET    /api/projects/{id}/status         获取状态
GET    /api/projects/{id}/export         导出资产
```

### WebSocket支持（可选）

用于实时流式输出：

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/projects/{id}');
ws.onmessage = (event) => {
    // 实时接收AI输出
    console.log(event.data);
};
```

## 工具模块设计

### novel_analyzer.py

**核心函数**:

```python
async def extract_style_keywords(novel_text: str) -> Dict
# 提取风格关键词

async def upload_novel(file_content: bytes, filename: str) -> str
# 处理上传的小说文件

async def extract_novel_summary(novel_text: str) -> str
# 生成小说摘要
```

### character_designer.py

**核心函数**:

```python
async def extract_characters(novel_text: str) -> List[Dict]
# 提取角色信息

async def generate_character_prompt(
    character_info: Dict,
    art_style: str
) -> str
# 生成角色图像提示词

async def generate_character_variations(
    base_character: Dict,
    variations: List[str]
) -> List[Dict]
# 生成角色变体
```

### storyboard_generator.py

**核心函数**:

```python
async def split_scenes(
    novel_text: str,
    target_duration: int
) -> List[Dict]
# 拆分场景

async def generate_shot_description(
    scene_content: str,
    characters: List[Dict],
    art_style: Dict,
    shot_type: str
) -> Dict
# 生成镜头描述

async def compose_scene_prompt(
    shot_description: Dict,
    art_style: Dict
) -> str
# 组合场景生成提示词
```

## 扩展性设计

### 添加新的Agent

1. 在 `agents/` 创建新的Agent配置
2. 在 `director_agent.yaml` 的 `sub_agents` 中引用
3. 如果是并行任务，使用 `ParallelAgent`

```yaml
# agents/video_composer_agent.yaml
root_agent:
  type: Agent
  name: video_composer
  tools:
    - name: veadk.tools.builtin_tools.video_generate.video_generate
```

### 添加新的工具

1. 在 `tools/` 创建新的Python模块
2. 定义async函数
3. 在Agent配置中引用

```python
# tools/audio_generator.py
async def generate_background_music(
    mood: str,
    duration: int
) -> str:
    """生成背景音乐"""
    # 实现逻辑
    return audio_url
```

### 集成其他模型

修改 `config.yaml`:

```yaml
model:
  custom_model:
    provider: custom
    api_base: https://custom-api.com
    api_key: ${CUSTOM_API_KEY}
```

在工具中使用:

```python
from veadk.config import settings
model = settings.model.custom_model
```

## 性能优化

### 1. 并行处理

使用 `ParallelAgent` 并行生成多个场景：

```yaml
scene_parallel_agent:
  type: ParallelAgent
  sub_agents:
    - ${scene_agent_1}
    - ${scene_agent_2}
    - ${scene_agent_3}
```

### 2. 缓存机制

缓存LLM响应避免重复调用：

```python
from functools import lru_cache

@lru_cache(maxsize=128)
async def cached_llm_call(prompt: str):
    # LLM调用
    pass
```

### 3. 异步处理

所有IO操作使用async/await：

```python
async def process_batch(items: List):
    tasks = [process_item(item) for item in items]
    results = await asyncio.gather(*tasks)
    return results
```

## 监控和调试

### 追踪系统

启用APMPlus追踪：

```yaml
tracing:
  enabled: true
  backend: apmplus
```

查看执行轨迹：

```python
runner.save_tracing_file(session_id)
```

### 日志系统

配置日志级别：

```yaml
logging:
  level: DEBUG  # INFO, WARNING, ERROR
```

### 指标收集

- Token消耗统计
- 响应时间监控
- 成功率追踪
- 用户行为分析

## 安全考虑

### 1. API认证

添加JWT认证：

```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def verify_token(credentials = Depends(security)):
    # 验证token
    pass
```

### 2. 数据加密

敏感数据加密存储：

```python
from cryptography.fernet import Fernet

def encrypt_data(data: str, key: bytes) -> bytes:
    f = Fernet(key)
    return f.encrypt(data.encode())
```

### 3. 访问控制

TOS使用签名URL限时访问：

```python
tos_url = ve_tos.build_tos_signed_url(
    object_key=key,
    expires=3600  # 1小时后过期
)
```

## 部署架构

### 单机部署

```
┌──────────────────────┐
│   Docker Container   │
│  ┌────────────────┐  │
│  │   FastAPI App  │  │
│  └────────────────┘  │
└──────────────────────┘
         │
    ┌────┴────┐
    │         │
PostgreSQL   TOS
```

### 分布式部署

```
        ┌─────────┐
        │ Load    │
        │ Balancer│
        └────┬────┘
             │
    ┌────────┼────────┐
    │        │        │
 ┌──▼──┐  ┌──▼──┐  ┌──▼──┐
 │App 1│  │App 2│  │App 3│
 └─────┘  └─────┘  └─────┘
             │
    ┌────────┼────────┐
    │        │        │
PostgreSQL  Redis   TOS
```

---

更多详细信息请参考 [README.md](README.md)

