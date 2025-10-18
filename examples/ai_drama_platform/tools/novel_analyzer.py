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

"""小说分析工具"""
from typing import Dict, List
import re


async def extract_style_keywords(novel_text: str) -> Dict:
    """
    从小说中提取美术风格关键词
    
    Args:
        novel_text: 小说文本内容
    
    Returns:
        Dict: 包含风格关键词、时代背景、氛围等信息
    """
    # 分析时代背景
    era_keywords = {
        "古代": ["古代", "古装", "朝代", "皇宫", "江湖", "武林", "宫廷", "寺庙"],
        "现代": ["现代", "都市", "城市", "公司", "手机", "电脑", "网络", "地铁"],
        "未来": ["未来", "科幻", "太空", "机器人", "赛博", "人工智能", "虚拟", "全息"],
        "奇幻": ["魔法", "异世界", "精灵", "龙", "魔兽", "魔力", "法术", "魔导"]
    }
    
    detected_era = "现代"
    max_count = 0
    for era, keywords in era_keywords.items():
        count = sum(1 for kw in keywords if kw in novel_text)
        if count > max_count:
            max_count = count
            detected_era = era
    
    # 分析氛围
    mood_keywords = {
        "暗黑": ["黑暗", "恐怖", "阴暗", "血腥", "邪恶", "诡异"],
        "温馨": ["温暖", "治愈", "温馨", "幸福", "美好", "欢乐"],
        "激烈": ["战斗", "激战", "冲突", "对决", "厮杀", "搏斗"],
        "浪漫": ["爱情", "浪漫", "约会", "表白", "甜蜜", "心动"],
        "悬疑": ["神秘", "诡异", "谜团", "悬疑", "线索", "真相"]
    }
    
    detected_mood = []
    for mood, keywords in mood_keywords.items():
        if any(kw in novel_text for kw in keywords):
            detected_mood.append(mood)
    
    if not detected_mood:
        detected_mood.append("中性")
    
    return {
        "era": detected_era,
        "mood": detected_mood,
        "style_suggestion": f"{detected_era}风格",
        "color_tone": _suggest_color_tone(detected_era, detected_mood),
        "art_style": _suggest_art_style(detected_era),
        "keywords": _generate_style_keywords(detected_era, detected_mood)
    }


def _suggest_color_tone(era: str, moods: List[str]) -> str:
    """建议色调"""
    if "暗黑" in moods:
        return "低饱和度，偏冷色调，强对比，神秘阴暗"
    elif "温馨" in moods:
        return "暖色调，柔和光线，高明度，舒适温暖"
    elif "激烈" in moods:
        return "高对比度，动态感强，冲击力强"
    elif "浪漫" in moods:
        return "柔和色调，粉色系，梦幻唯美"
    elif era == "古代":
        return "典雅色调，中国传统配色，水墨质感"
    elif era == "未来":
        return "霓虹色彩，赛博朋克风格，科技蓝紫"
    return "自然色调，平衡明度，真实质感"


def _suggest_art_style(era: str) -> str:
    """建议艺术风格"""
    style_map = {
        "古代": "中国古风插画，工笔画风格，水墨渲染",
        "现代": "写实风格，电影质感，纪实摄影",
        "未来": "赛博朋克，科幻概念艺术，霓虹光效",
        "奇幻": "奇幻插画，魔幻风格，史诗级场景"
    }
    return style_map.get(era, "电影写实风格")


def _generate_style_keywords(era: str, moods: List[str]) -> List[str]:
    """生成风格关键词"""
    keywords = []
    
    # 时代关键词
    era_kw = {
        "古代": ["chinese ancient style", "traditional", "ink painting"],
        "现代": ["modern", "realistic", "contemporary", "cinematic"],
        "未来": ["cyberpunk", "futuristic", "sci-fi", "neon", "holographic"],
        "奇幻": ["fantasy", "magical", "epic", "mystical"]
    }
    keywords.extend(era_kw.get(era, ["cinematic"]))
    
    # 氛围关键词
    mood_kw = {
        "暗黑": ["dark", "moody", "noir", "gothic"],
        "温馨": ["warm", "cozy", "soft lighting", "heartwarming"],
        "激烈": ["dynamic", "intense", "dramatic", "action-packed"],
        "浪漫": ["romantic", "dreamy", "soft", "pastel"],
        "悬疑": ["mysterious", "suspenseful", "enigmatic"]
    }
    for mood in moods:
        keywords.extend(mood_kw.get(mood, []))
    
    # 通用质量关键词
    keywords.extend(["high quality", "detailed", "professional", "masterpiece"])
    
    return keywords


async def upload_novel(file_content: bytes, filename: str) -> str:
    """
    上传小说文件并返回内容
    
    Args:
        file_content: 文件内容
        filename: 文件名
    
    Returns:
        str: 小说文本内容
    """
    # 支持txt和常见文档格式
    if filename.endswith('.txt'):
        return file_content.decode('utf-8', errors='ignore')
    elif filename.endswith('.md'):
        return file_content.decode('utf-8', errors='ignore')
    # TODO: 支持其他格式（docx, pdf等）
    # 可以集成python-docx, PyPDF2等库
    return file_content.decode('utf-8', errors='ignore')


async def extract_novel_summary(novel_text: str, max_length: int = 200) -> str:
    """
    提取小说摘要
    
    Args:
        novel_text: 小说全文
        max_length: 最大摘要长度
    
    Returns:
        str: 小说摘要
    """
    # 简单实现：取前N个字符
    # TODO: 使用LLM生成更好的摘要
    if len(novel_text) <= max_length:
        return novel_text
    
    summary = novel_text[:max_length]
    # 尝试在句号处截断
    last_period = summary.rfind('。')
    if last_period > max_length // 2:
        summary = summary[:last_period + 1]
    else:
        summary += "..."
    
    return summary

