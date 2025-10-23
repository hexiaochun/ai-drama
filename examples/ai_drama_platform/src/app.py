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

"""FastAPI应用 - AI短剧平台后端"""
import os
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List, Dict
import asyncio
import json

from veadk import Runner
from veadk.agent_builder import AgentBuilder
from veadk.memory.short_term_memory import ShortTermMemory
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from project_manager import ProjectManager

app = FastAPI(
    title="AI短剧制作平台API",
    description="基于VeADK的AI短剧自动化制作平台",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化
agent_builder = AgentBuilder()
project_manager = ProjectManager()

# 挂载静态文件（前端页面）
# app.mount("/static", StaticFiles(directory="frontend"), name="static")


class ProjectCreateRequest(BaseModel):
    """创建项目请求"""
    novel_text: Optional[str] = None
    project_name: str


class MessageRequest(BaseModel):
    """发送消息请求"""
    project_id: str
    message: str
    stage: str  # art_style, character, storyboard, scene


class RevisionRequest(BaseModel):
    """修改请求"""
    project_id: str
    stage: str
    item_id: str
    revision_instruction: str


@app.get("/")
async def root():
    """首页"""
    return {
        "message": "欢迎使用AI短剧制作平台",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.post("/api/projects/create")
async def create_project(request: ProjectCreateRequest):
    """创建新项目"""
    try:
        # 创建项目
        project = await project_manager.create_project(
            name=request.project_name,
            novel_text=request.novel_text
        )
        
        return {
            "success": True,
            "project_id": project["id"],
            "message": "项目创建成功",
            "project": project
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects")
async def list_projects(limit: int = 10, offset: int = 0):
    """列出所有项目"""
    try:
        projects = await project_manager.list_projects(limit, offset)
        return {
            "success": True,
            "projects": projects,
            "total": len(projects)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    """获取项目详情"""
    try:
        project = await project_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        return {
            "success": True,
            "project": project
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/projects/{project_id}/upload-novel")
async def upload_novel(project_id: str, file: UploadFile = File(...)):
    """上传小说文件"""
    try:
        project = await project_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        content = await file.read()
        novel_text = content.decode('utf-8', errors='ignore')
        
        await project_manager.update_novel(project_id, novel_text)
        
        return {
            "success": True,
            "message": "小说上传成功",
            "filename": file.filename,
            "length": len(novel_text)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/projects/{project_id}/start")
async def start_production(project_id: str):
    """开始制作流程"""
    try:
        project = await project_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        if not project["novel_text"]:
            raise HTTPException(status_code=400, detail="请先上传小说内容")
        
        # 加载Agent配置
        project_root = os.path.dirname(os.path.dirname(__file__))
        director_agent = agent_builder.build(
            path=os.path.join(project_root, "agents/director_agent.yaml")
        )
        
        # 初始化Runner和内存
        short_term_memory = ShortTermMemory(backend="local")
        
        runner = Runner(
            agent=director_agent,
            short_term_memory=short_term_memory,
            app_name="ai_drama_platform",
            user_id=project_id,
        )
        
        # 保存Runner到项目管理器
        project_manager.set_runner(project_id, runner)
        
        # 开始第一阶段：美术风格分析
        novel_preview = project["novel_text"][:1000]
        if len(project["novel_text"]) > 1000:
            novel_preview += "..."
        
        initial_prompt = f"""
我要制作一个AI短剧，这是小说内容：

{novel_preview}

请开始第一阶段：美术风格分析。
请仔细分析小说的时代背景、氛围特点，并提取适合的美术风格关键词。
"""
        
        session_id = f"{project_id}_art_style"
        response = await runner.run(
            messages=initial_prompt,
            user_id=project_id,
            session_id=session_id
        )
        
        # 更新项目状态
        await project_manager.update_stage(project_id, "art_style", {
            "status": "in_progress",
            "response": response
        })
        
        await project_manager.add_message(
            project_id, "art_style", initial_prompt, response
        )
        
        return {
            "success": True,
            "stage": "art_style",
            "response": response,
            "message": "已开始美术风格分析阶段"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/projects/{project_id}/message")
async def send_message(request: MessageRequest):
    """发送消息（用于修改和确认）"""
    try:
        project = await project_manager.get_project(request.project_id)
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        runner = project_manager.get_runner(request.project_id)
        if not runner:
            raise HTTPException(status_code=404, detail="项目Runner未找到，请先开始制作")
        
        session_id = f"{request.project_id}_{request.stage}"
        
        # 运行Agent
        response = await runner.run(
            messages=request.message,
            user_id=request.project_id,
            session_id=session_id
        )
        
        # 更新项目状态
        await project_manager.add_message(
            request.project_id,
            request.stage,
            request.message,
            response
        )
        
        return {
            "success": True,
            "response": response
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/projects/{project_id}/stage/{stage}/confirm")
async def confirm_stage(project_id: str, stage: str):
    """确认当前阶段，进入下一阶段"""
    try:
        project = await project_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        runner = project_manager.get_runner(project_id)
        if not runner:
            raise HTTPException(status_code=404, detail="项目Runner未找到")
        
        # 更新当前阶段为已完成
        await project_manager.update_stage(project_id, stage, {
            "status": "completed"
        })
        
        stage_order = ["art_style", "character", "storyboard", "scene"]
        stage_names = {
            "art_style": "美术风格分析",
            "character": "角色设计",
            "storyboard": "分镜脚本制作",
            "scene": "场景分镜绘制"
        }
        
        current_index = stage_order.index(stage)
        
        if current_index < len(stage_order) - 1:
            next_stage = stage_order[current_index + 1]
            next_stage_name = stage_names[next_stage]
            
            # 发送进入下一阶段的消息
            prompt = f"""
当前阶段【{stage_names[stage]}】已确认完成。

现在开始下一阶段：【{next_stage_name}】

请根据前面阶段的成果，继续进行{next_stage_name}的工作。
"""
            session_id = f"{project_id}_{next_stage}"
            
            response = await runner.run(
                messages=prompt,
                user_id=project_id,
                session_id=session_id
            )
            
            await project_manager.update_stage(project_id, next_stage, {
                "status": "in_progress",
                "response": response
            })
            
            await project_manager.add_message(
                project_id, next_stage, prompt, response
            )
            
            return {
                "success": True,
                "next_stage": next_stage,
                "next_stage_name": next_stage_name,
                "response": response,
                "message": f"已进入{next_stage_name}阶段"
            }
        else:
            # 全部完成
            await project_manager.complete_project(project_id)
            return {
                "success": True,
                "message": "🎉 恭喜！所有阶段已完成，项目制作完成！",
                "completed": True
            }
            
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects/{project_id}/status")
async def get_project_status(project_id: str):
    """获取项目状态"""
    try:
        project = await project_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        return {
            "success": True,
            "project": project
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects/{project_id}/export")
async def export_project(project_id: str):
    """导出项目所有资产"""
    try:
        project = await project_manager.get_project(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        # 整理所有生成的资产
        assets = {
            "art_style": project.get("stages", {}).get("art_style", {}),
            "characters": project.get("stages", {}).get("character", {}),
            "storyboard": project.get("stages", {}).get("storyboard", {}),
            "scenes": project.get("stages", {}).get("scene", {})
        }
        
        return {
            "success": True,
            "project_name": project["name"],
            "project_id": project["id"],
            "created_at": project["created_at"],
            "completed_at": project.get("completed_at"),
            "assets": assets,
            "all_images": project["assets"]["images"],
            "all_videos": project["assets"]["videos"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/projects/{project_id}")
async def delete_project(project_id: str):
    """删除项目"""
    try:
        success = await project_manager.delete_project(project_id)
        if not success:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        return {
            "success": True,
            "message": "项目已删除"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

