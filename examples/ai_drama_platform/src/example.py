#!/usr/bin/env python3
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
AI短剧平台使用示例

演示如何使用VeADK的Runner和Agent完成短剧制作
"""
import sys
import os
import asyncio

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from veadk import Runner
from veadk.agent_builder import AgentBuilder
from veadk.memory.short_term_memory import ShortTermMemory


async def main():
    """主函数"""
    
    print("🎬 AI短剧制作平台 - 使用示例")
    print("=" * 60)
    
    # 示例小说内容
    novel_text = """
    2077年的夜晚，霓虹灯照亮了整座城市。
    
    李明坐在他狭小的地下室里，手指在键盘上飞舞。作为一名黑客，
    他刚刚发现了一个惊天秘密——大公司正在通过植入芯片控制人们的思想。
    
    他必须把这个消息传递出去，但时间不多了。追踪他的安全部队
    已经越来越近。
    
    窗外传来飞行器的轰鸣声，李明知道，决定命运的时刻到了...
    """
    
    print("\n📖 小说内容：")
    print(novel_text)
    print("\n" + "=" * 60)
    
    # 1. 加载导演Agent
    print("\n🎯 步骤1: 加载导演Agent...")
    agent_builder = AgentBuilder()
    project_root = os.path.dirname(os.path.dirname(__file__))
    director = agent_builder.build(
        path=os.path.join(project_root, "agents/director_agent.yaml")
    )
    print("✅ 导演Agent加载完成")
    
    # 2. 创建Runner和内存
    print("\n🎯 步骤2: 初始化Runner和内存...")
    memory = ShortTermMemory(backend="local")
    runner = Runner(
        agent=director,
        short_term_memory=memory,
        app_name="ai_drama_platform_demo",
        user_id="demo_user"
    )
    print("✅ Runner初始化完成")
    
    # 3. 开始第一阶段：美术风格分析
    print("\n" + "=" * 60)
    print("🎨 阶段1: 美术风格分析")
    print("=" * 60)
    
    stage1_prompt = f"""
我要制作一个AI短剧，这是小说内容：

{novel_text}

请开始第一阶段：美术风格分析。
请分析小说的时代背景、氛围特点，并提取适合的美术风格关键词。
"""
    
    print("\n🤖 AI正在分析美术风格...")
    response1 = await runner.run(
        messages=stage1_prompt,
        session_id="demo_art_style"
    )
    
    print("\n💬 AI回复：")
    print(response1)
    
    # 4. 模拟用户修改风格
    print("\n" + "-" * 60)
    print("👤 用户: 请把风格改成更加暗黑和神秘的赛博朋克风格")
    print("-" * 60)
    
    response1_revision = await runner.run(
        messages="请把风格改成更加暗黑和神秘的赛博朋克风格，增加霓虹灯效果",
        session_id="demo_art_style"
    )
    
    print("\n💬 AI回复：")
    print(response1_revision)
    
    # 5. 确认第一阶段，进入角色设计
    print("\n" + "=" * 60)
    print("👤 角色设计")
    print("=" * 60)
    
    stage2_prompt = """
美术风格已确认。现在进入第二阶段：角色设计。
请根据小说内容和刚才确定的美术风格，设计主要角色的形象。
"""
    
    print("\n🤖 AI正在设计角色...")
    response2 = await runner.run(
        messages=stage2_prompt,
        session_id="demo_character"
    )
    
    print("\n💬 AI回复：")
    print(response2)
    
    # 6. 展示后续流程
    print("\n" + "=" * 60)
    print("📝 后续流程说明")
    print("=" * 60)
    print("""
接下来的步骤：

3️⃣ 分镜脚本制作
   - AI会将小说拆分成8-15个场景
   - 为每个场景编写详细的分镜描述
   - 包含镜头类型、角色动作、环境等

4️⃣ 场景分镜绘制
   - 根据分镜脚本生成每个场景的草图
   - 确保角色形象和美术风格统一
   - 生成完整的分镜图序列

在每个阶段，你都可以：
✅ 多轮对话修改
✅ 调整细节
✅ 重新生成
✅ 确认后进入下一阶段
    """)
    
    print("\n" + "=" * 60)
    print("🎉 示例完成！")
    print("=" * 60)
    print("""
完整使用方法：
1. 启动API服务：python app.py
2. 访问API文档：http://localhost:8000/docs
3. 打开前端页面：frontend/index.html

更多信息请查看 README.md
    """)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  程序被用户中断")
    except Exception as e:
        print(f"\n\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

