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
AI短剧平台Agent入口文件
供adk web命令使用
"""
import sys
import os
import yaml

# 切换到项目根目录，确保config.yaml能被正确加载
project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(project_dir)

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(project_dir, "../.."))

# 手动加载config.yaml并设置环境变量
# 这样做是为了确保在导入veadk模块之前，所有必需的环境变量都已设置
config_path = os.path.join(project_dir, "configs/config.yaml")
if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        config_data = yaml.safe_load(f)
    
    # 设置模型相关的环境变量
    if 'model' in config_data:
        if 'agent' in config_data['model']:
            agent_config = config_data['model']['agent']
            os.environ['MODEL_AGENT_API_KEY'] = str(agent_config.get('api_key', ''))
            os.environ['MODEL_AGENT_API_BASE'] = str(agent_config.get('api_base', ''))
            os.environ['MODEL_AGENT_NAME'] = str(agent_config.get('name', ''))
        
        if 'image' in config_data['model']:
            image_config = config_data['model']['image']
            os.environ['MODEL_IMAGE_API_KEY'] = str(image_config.get('api_key', ''))
            os.environ['MODEL_IMAGE_API_BASE'] = str(image_config.get('api_base', ''))
            os.environ['MODEL_IMAGE_NAME'] = str(image_config.get('name', ''))

# 现在可以安全地导入veadk模块
from veadk import config  # noqa

from veadk.agent_builder import AgentBuilder
from veadk.memory.short_term_memory import ShortTermMemory
from veadk.tracing.telemetry.opentelemetry_tracer import OpentelemetryTracer
from veadk.tracing.telemetry.exporters.apmplus_exporter import APMPlusExporter, APMPlusExporterConfig
from google.adk.runners import RunConfig

# 初始化 APM 追踪器
# 从配置文件中读取追踪配置
tracing_config = config_data.get('tracing', {})
if tracing_config.get('enabled', False):
    # 创建 APMPlus 导出器
    apmplus_config = APMPlusExporterConfig(
        app_key=tracing_config.get('config', {}).get('token', ''),
        service_name=config_data.get('platform', {}).get('app_name', 'ai_drama_platform')
    )
    
    # 初始化追踪器
    tracer = OpentelemetryTracer(
        exporters=[APMPlusExporter(config=apmplus_config)]
    )
    print(f"✓ APM 追踪已启用，服务名称: {apmplus_config.service_name}")
else:
    tracer = None
    print("✗ APM 追踪未启用")

# 加载Director Agent
agent_builder = AgentBuilder()
root_agent = agent_builder.build(path="configs/root_agent.yaml")

# 配置短期记忆
short_term_memory = ShortTermMemory(backend="local")

# 创建agent_run_config（供adk web使用）
class AgentRunConfig:
    """Agent运行配置"""
    def __init__(self):
        self.agent = root_agent
        self.short_term_memory = short_term_memory
        self.run_config = RunConfig()
        self.tracer = tracer  # 添加追踪器

agent_run_config = AgentRunConfig()

# 导出变量（供adk web自动发现）
__all__ = ['root_agent', 'agent_run_config', 'tracer']

