# Copyright (c) 2025 Beijing Volcano Engine Technology Co., Ltd. and/or its affiliates.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
AI短剧平台 Agent 入口文件（用于 veadk web 命令）

这是一个轻量级的入口文件，用于让 veadk web (或 adk web) 命令能够找到 Agent 配置。

为什么需要这个文件？
- veadk web 命令需要在项目根目录找到 agent.py 或 root_agent.yaml
- 为了保持清晰的目录结构，我们将实际实现放在 src/agent_impl.py
- 这个文件作为桥梁，导入并暴露 src/agent_impl.py 中的内容

使用方式：
1. 在项目根目录执行：veadk web 或 adk web
2. 访问：http://localhost:8000

实际的 Agent 定义在 src/agent_impl.py 中。
"""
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

