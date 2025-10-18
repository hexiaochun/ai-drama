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

"""角色设计工具"""
from typing import Dict, List
import re


async def extract_characters(novel_text: str, max_characters: int = 5) -> List[Dict]:
    """
    从小说中提取主要角色信息
    
    Args:
        novel_text: 小说文本
        max_characters: 最多提取角色数
    
    Returns:
        List[Dict]: 角色信息列表
    """
    # 简化版实现：使用规则提取
    # TODO: 集成NER模型或使用LLM提取更准确的角色信息
    
    characters = []
    
    # 简单的人名识别模式（中文）
    # 寻找常见的角色描述模式
    patterns = [
        r'([^\s，。！？]{2,4})(?:是|为|乃)(?:一个|一位)?(.{1,20}?)(?:的)?(?:人|男子|女子|少年|少女)',
        r'(?:名叫|叫做|名为)([^\s，。！？]{2,4})',
        r'([^\s，。！？]{2,4})(?:心想|暗想|说道|笑道|道)',
    ]
    
    found_names = set()
    for pattern in patterns:
        matches = re.findall(pattern, novel_text)
        for match in matches:
            if isinstance(match, tuple):
                name = match[0]
            else:
                name = match
            if 2 <= len(name) <= 4 and name not in found_names:
                found_names.add(name)
                if len(found_names) >= max_characters:
                    break
    
    # 为每个角色创建基础信息
    for name in list(found_names)[:max_characters]:
        characters.append({
            "name": name,
            "gender": "未知",
            "age": "未知",
            "appearance": "",
            "personality": "",
            "role": "角色"
        })
    
    return characters


async def generate_character_prompt(
    character_info: Dict,
    art_style: str,
    view_angle: str = "front",
    additional_requirements: str = ""
) -> str:
    """
    生成角色图像的提示词
    
    Args:
        character_info: 角色信息字典
        art_style: 美术风格
        view_angle: 视角（front/side/back）
        additional_requirements: 用户额外要求
    
    Returns:
        str: 图像生成提示词
    """
    name = character_info.get("name", "角色")
    gender = character_info.get("gender", "")
    age = character_info.get("age", "")
    appearance = character_info.get("appearance", "")
    personality = character_info.get("personality", "")
    clothing = character_info.get("clothing", "")
    
    # 构建提示词
    view_dict = {
        "front": "正面全身像，面向镜头",
        "side": "侧面全身像，90度侧身",
        "back": "背面全身像"
    }
    
    prompt_parts = [
        f"角色设计: {name}",
        f"艺术风格: {art_style}",
        view_dict.get(view_angle, "正面全身像"),
    ]
    
    if gender:
        prompt_parts.append(f"性别: {gender}")
    if age:
        prompt_parts.append(f"年龄: {age}")
    if appearance:
        prompt_parts.append(f"外貌: {appearance}")
    if clothing:
        prompt_parts.append(f"服装: {clothing}")
    if personality:
        prompt_parts.append(f"气质: {personality}")
    
    prompt_parts.extend([
        "白色背景或简洁背景",
        "角色设计图",
        "高清晰度",
        "专业插画",
        "完整全身",
        "细节丰富"
    ])
    
    if additional_requirements:
        prompt_parts.append(additional_requirements)
    
    prompt = ", ".join(prompt_parts)
    return prompt


async def generate_character_variations(
    base_character: Dict,
    variations: List[str]
) -> List[Dict]:
    """
    生成角色的多个变体
    
    Args:
        base_character: 基础角色信息
        variations: 变体列表（如：['正面', '侧面', '表情1', '表情2']）
    
    Returns:
        List[Dict]: 变体角色信息列表
    """
    character_variations = []
    
    for variation in variations:
        variant = base_character.copy()
        variant['variation'] = variation
        character_variations.append(variant)
    
    return character_variations


def validate_character_info(character_info: Dict) -> bool:
    """
    验证角色信息是否完整
    
    Args:
        character_info: 角色信息
    
    Returns:
        bool: 是否有效
    """
    required_fields = ['name']
    return all(field in character_info for field in required_fields)

