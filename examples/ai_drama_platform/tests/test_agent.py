#!/usr/bin/env python3
"""测试Agent是否能正确加载"""

import sys
import os

# 切换到项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(project_root)

# 将 src 目录添加到 Python 路径
sys.path.insert(0, os.path.join(project_root, 'src'))

print("=" * 60)
print("🧪 AI短剧平台 - Agent加载测试")
print("=" * 60)

try:
    # 导入agent模块
    import agent_impl as agent
    
    print("\n✅ Agent模块导入成功！\n")
    
    # 检查root_agent
    print(f"📋 Agent信息:")
    print(f"  - 名称: {agent.root_agent.name}")
    print(f"  - 类型: {type(agent.root_agent).__name__}")
    print(f"  - 描述: {agent.root_agent.description}")
    
    # 检查子Agent
    if hasattr(agent.root_agent, 'sub_agents'):
        print(f"\n📦 子Agent数量: {len(agent.root_agent.sub_agents)}")
        for idx, sub_agent in enumerate(agent.root_agent.sub_agents, 1):
            tools_count = len(sub_agent.tools) if hasattr(sub_agent, 'tools') else 0
            print(f"  {idx}. {sub_agent.name} - {tools_count} 个工具")
    
    # 检查环境变量
    print(f"\n🔑 环境变量检查:")
    env_vars = ['MODEL_AGENT_API_KEY', 'MODEL_AGENT_API_BASE', 'MODEL_IMAGE_API_KEY']
    for var in env_vars:
        value = os.environ.get(var, '未设置')
        if value != '未设置' and len(value) > 20:
            value = value[:20] + '...'
        print(f"  - {var}: {value}")
    
    print("\n" + "=" * 60)
    print("✅ 所有测试通过！Agent已准备就绪。")
    print("=" * 60)
    print("\n💡 提示：现在可以运行以下命令启动平台：")
    print("   python src/app.py")
    print("   或")
    print("   ./scripts/run.sh")
    print("\n   然后在浏览器中访问: http://localhost:8000")
    print()
    
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

