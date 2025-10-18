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

"""分镜脚本生成工具"""
from typing import Dict, List


async def split_scenes(
    novel_text: str,
    target_duration: int = 60,  # 目标时长（秒）
    scene_duration: int = 5      # 每个场景时长
) -> List[Dict]:
    """
    将小说拆分成多个场景
    
    Args:
        novel_text: 小说文本
        target_duration: 目标总时长（秒）
        scene_duration: 每个场景平均时长
    
    Returns:
        List[Dict]: 场景列表
    """
    num_scenes = target_duration // scene_duration
    
    # TODO: 智能场景切分
    # 1. 识别情节转折点
    # 2. 识别场景变化（地点、时间、人物变化）
    # 3. 平衡每个场景的内容量
    
    # 简化实现：按段落平均切分
    paragraphs = [p.strip() for p in novel_text.split('\n') if p.strip()]
    
    if len(paragraphs) == 0:
        return []
    
    scenes = []
    paragraphs_per_scene = max(1, len(paragraphs) // num_scenes)
    
    for i in range(0, len(paragraphs), paragraphs_per_scene):
        scene_content = '\n'.join(paragraphs[i:i + paragraphs_per_scene])
        scenes.append({
            "scene_number": len(scenes) + 1,
            "content": scene_content,
            "duration": scene_duration,
            "shot_type": _suggest_shot_type(len(scenes))
        })
        
        if len(scenes) >= num_scenes:
            break
    
    return scenes


def _suggest_shot_type(scene_index: int) -> str:
    """根据场景位置建议镜头类型"""
    # 简单规则：开头用远景，中间穿插中景和特写，结尾用远景
    if scene_index == 0:
        return "wide"  # 开场远景
    elif scene_index % 3 == 0:
        return "close"  # 每3个场景一个特写
    else:
        return "medium"  # 其他用中景


async def generate_shot_description(
    scene_content: str,
    scene_number: int,
    characters: List[Dict],
    art_style: Dict,
    shot_type: str = "medium"
) -> Dict:
    """
    生成单个镜头的详细描述
    
    Args:
        scene_content: 场景文本内容
        scene_number: 场景编号
        characters: 可用的角色列表
        art_style: 美术风格信息
        shot_type: 镜头类型（wide/medium/close）
    
    Returns:
        Dict: 镜头描述信息
    """
    shot_type_desc = {
        "wide": "远景镜头 - 展示整体环境和场景布局",
        "medium": "中景镜头 - 展示人物和周围环境的关系",
        "close": "特写镜头 - 聚焦人物表情或关键物体"
    }
    
    # 识别场景中出现的角色
    present_characters = []
    for char in characters:
        if char["name"] in scene_content:
            present_characters.append(char)
    
    # 分析场景环境
    location = _extract_location(scene_content)
    time_of_day = _extract_time(scene_content)
    
    description = {
        "scene_number": f"{scene_number:03d}",
        "shot_type": shot_type,
        "shot_description": shot_type_desc[shot_type],
        "location": location,
        "time_of_day": time_of_day,
        "characters": [c["name"] for c in present_characters],
        "character_details": present_characters,
        "action": _extract_action(scene_content),
        "environment": location,
        "lighting": _suggest_lighting(time_of_day, art_style),
        "camera_movement": "固定镜头",
        "duration": 5,
        "atmosphere": _analyze_atmosphere(scene_content),
        "dialogue": _extract_dialogue(scene_content)
    }
    
    return description


def _extract_location(text: str) -> str:
    """提取场景地点"""
    # 简单实现：寻找地点关键词
    location_keywords = {
        "室内": ["房间", "屋内", "室内", "家中", "办公室", "教室"],
        "室外": ["街道", "公园", "广场", "室外", "户外", "马路"],
        "特殊": ["宫殿", "寺庙", "商场", "餐厅", "咖啡厅"]
    }
    
    for location_type, keywords in location_keywords.items():
        for keyword in keywords:
            if keyword in text:
                return keyword
    
    return "未指定地点"


def _extract_time(text: str) -> str:
    """提取时间"""
    time_keywords = {
        "清晨": ["清晨", "早晨", "黎明"],
        "白天": ["白天", "上午", "中午", "下午"],
        "傍晚": ["傍晚", "黄昏", "日落"],
        "夜晚": ["夜晚", "深夜", "午夜"]
    }
    
    for time, keywords in time_keywords.items():
        for keyword in keywords:
            if keyword in text:
                return time
    
    return "白天"


def _extract_action(text: str) -> str:
    """提取主要动作"""
    # 简单实现：提取动词
    # TODO: 使用NLP工具进行更准确的动作提取
    action_verbs = ["走", "跑", "坐", "站", "看", "说", "笑", "哭", "打", "战斗"]
    
    for verb in action_verbs:
        if verb in text:
            return f"角色{verb}"
    
    return "静态场景"


def _suggest_lighting(time_of_day: str, art_style: Dict) -> str:
    """建议光线"""
    lighting_map = {
        "清晨": "柔和的晨光，金色光线从侧面照射",
        "白天": "明亮自然光，均匀照明",
        "傍晚": "温暖的夕阳光线，长阴影",
        "夜晚": "人工光源，强烈的明暗对比"
    }
    
    base_lighting = lighting_map.get(time_of_day, "自然光")
    
    # 根据风格调整
    if "暗黑" in art_style.get("mood", []):
        base_lighting += "，阴影深重，神秘感"
    
    return base_lighting


def _analyze_atmosphere(text: str) -> str:
    """分析氛围"""
    atmosphere_keywords = {
        "紧张": ["紧张", "急促", "危险"],
        "温馨": ["温暖", "舒适", "愉快"],
        "悲伤": ["悲伤", "哭泣", "失落"],
        "激动": ["激动", "兴奋", "热血"]
    }
    
    for atmosphere, keywords in atmosphere_keywords.items():
        for keyword in keywords:
            if keyword in text:
                return atmosphere
    
    return "平静"


def _extract_dialogue(text: str) -> str:
    """提取对话或旁白"""
    # 提取引号中的内容
    import re
    dialogues = re.findall(r'[""](.*?)[""]', text)
    
    if dialogues:
        return dialogues[0][:50]  # 返回第一句对话，限制长度
    
    # 如果没有对话，返回旁白（文本前50字）
    return text[:50] + "..." if len(text) > 50 else text


async def compose_scene_prompt(
    shot_description: Dict,
    art_style: Dict,
    characters: List[Dict]
) -> str:
    """
    组合场景生成提示词
    
    Args:
        shot_description: 分镜描述
        art_style: 美术风格
        characters: 角色信息
    
    Returns:
        str: 图像生成提示词
    """
    prompt_parts = []
    
    # 美术风格
    if "keywords" in art_style:
        prompt_parts.append(", ".join(art_style["keywords"][:3]))
    
    # 镜头类型
    shot_type_prompts = {
        "wide": "wide shot, establishing shot, full environment",
        "medium": "medium shot, half body, environmental context",
        "close": "close-up, facial expression, detailed"
    }
    prompt_parts.append(shot_type_prompts.get(shot_description["shot_type"], ""))
    
    # 角色
    if shot_description["characters"]:
        char_names = ", ".join(shot_description["characters"])
        prompt_parts.append(f"characters: {char_names}")
    
    # 动作
    if shot_description["action"]:
        prompt_parts.append(shot_description["action"])
    
    # 环境
    if shot_description["environment"]:
        prompt_parts.append(f"location: {shot_description['environment']}")
    
    # 光线
    if shot_description["lighting"]:
        prompt_parts.append(shot_description["lighting"])
    
    # 氛围
    if shot_description["atmosphere"]:
        prompt_parts.append(f"{shot_description['atmosphere']} atmosphere")
    
    # 质量关键词
    prompt_parts.extend([
        "cinematic composition",
        "professional storyboard",
        "high quality",
        "detailed"
    ])
    
    prompt = ", ".join(filter(None, prompt_parts))
    return prompt

