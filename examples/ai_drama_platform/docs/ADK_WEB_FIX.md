# adk web 兼容性修复说明

## 问题

重构后使用 `adk web` 或 `veadk web` 启动时报错：

```
No root_agent found for 'ai_drama_platform'. 
Searched in 'ai_drama_platform.agent.root_agent', 
'ai_drama_platform.root_agent' and 'ai_drama_platform/root_agent.yaml'.
```

## 原因

`veadk web` 命令需要在项目根目录找到以下之一：
1. `agent.py` 模块中的 `root_agent` 变量
2. `root_agent.yaml` 文件

重构后，我们将 `agent.py` 移到了 `src/agent.py`，`root_agent.yaml` 移到了 `configs/root_agent.yaml`，导致 `veadk web` 无法找到。

## 解决方案

### 1. 文件重命名
将 `src/agent.py` 重命名为 `src/agent_impl.py`，避免循环导入。

### 2. 创建入口文件
在项目根目录创建 `agent.py` 作为入口文件：

```python
# agent.py
import sys
import os

# 添加 src 目录到 Python 路径
project_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(project_dir, 'src')
sys.path.insert(0, src_dir)

# 从 src/agent_impl.py 导入所有需要暴露的变量
from agent_impl import (
    root_agent,
    agent_run_config,
    tracer
)

# 确保这些变量可以被 adk web 发现
__all__ = ['root_agent', 'agent_run_config', 'tracer']
```

### 3. 更新测试文件
更新 `tests/test_agent.py` 导入为 `import agent_impl as agent`。

## 验证

```bash
cd /path/to/veadk-python/examples/ai_drama_platform

# 测试导入
python -c "import agent; print('✅ 成功'); print(f'root_agent: {agent.root_agent.name}')"

# 启动 web 服务
veadk web
# 或
adk web
```

## 最终目录结构

```
ai_drama_platform/
├── agent.py                 # 🚪 入口文件（用于 veadk web）
├── src/
│   ├── agent_impl.py        # 🔧 实际 Agent 实现
│   ├── app.py
│   ├── project_manager.py
│   └── example.py
├── configs/
│   ├── config.yaml
│   └── root_agent.yaml
└── ...
```

## 优点

1. ✅ 完全兼容 `veadk web` 命令
2. ✅ 保持了清晰的目录结构
3. ✅ 源代码集中在 `src/` 目录
4. ✅ 配置文件集中在 `configs/` 目录
5. ✅ 入口文件清晰简洁，易于理解

## 相关文件

- `/agent.py` - 入口文件
- `/src/agent_impl.py` - 实际实现
- `/tests/test_agent.py` - 测试文件
- `/REFACTORING_SUMMARY.md` - 重构总结

---

修复时间：2025-10-18

