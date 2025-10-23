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

"""项目状态管理器"""
from typing import Dict, Optional, List
import uuid
from datetime import datetime
from veadk import Runner


class ProjectManager:
    """管理所有项目的状态和Runner实例"""
    
    def __init__(self):
        self.projects: Dict[str, Dict] = {}
        self.runners: Dict[str, Runner] = {}
    
    async def create_project(self, name: str, novel_text: Optional[str] = None) -> Dict:
        """创建新项目"""
        project_id = str(uuid.uuid4())
        
        project = {
            "id": project_id,
            "name": name,
            "novel_text": novel_text,
            "novel_summary": "",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "current_stage": "initial",
            "stages": {
                "art_style": {
                    "status": "pending",
                    "revisions": [],
                    "messages": [],
                    "data": {}
                },
                "character": {
                    "status": "pending",
                    "revisions": [],
                    "messages": [],
                    "data": {}
                },
                "storyboard": {
                    "status": "pending",
                    "revisions": [],
                    "messages": [],
                    "data": {}
                },
                "scene": {
                    "status": "pending",
                    "revisions": [],
                    "messages": [],
                    "data": {}
                }
            },
            "assets": {
                "images": [],
                "videos": [],
                "documents": []
            }
        }
        
        self.projects[project_id] = project
        return project
    
    async def get_project(self, project_id: str) -> Optional[Dict]:
        """获取项目信息"""
        return self.projects.get(project_id)
    
    async def update_novel(self, project_id: str, novel_text: str):
        """更新小说内容"""
        if project_id in self.projects:
            self.projects[project_id]["novel_text"] = novel_text
            self.projects[project_id]["updated_at"] = datetime.now().isoformat()
    
    def set_runner(self, project_id: str, runner: Runner):
        """设置项目的Runner实例"""
        self.runners[project_id] = runner
    
    def get_runner(self, project_id: str) -> Optional[Runner]:
        """获取项目的Runner实例"""
        return self.runners.get(project_id)
    
    async def update_stage(self, project_id: str, stage: str, data: Dict):
        """更新阶段状态"""
        if project_id in self.projects:
            self.projects[project_id]["stages"][stage].update(data)
            self.projects[project_id]["current_stage"] = stage
            self.projects[project_id]["updated_at"] = datetime.now().isoformat()
    
    async def add_message(
        self, 
        project_id: str, 
        stage: str, 
        user_msg: str, 
        ai_response: str
    ):
        """添加对话记录"""
        if project_id in self.projects:
            if "messages" not in self.projects[project_id]["stages"][stage]:
                self.projects[project_id]["stages"][stage]["messages"] = []
            
            self.projects[project_id]["stages"][stage]["messages"].append({
                "timestamp": datetime.now().isoformat(),
                "user": user_msg,
                "ai": ai_response
            })
    
    async def add_asset(
        self,
        project_id: str,
        asset_type: str,
        asset_url: str,
        metadata: Optional[Dict] = None
    ):
        """添加资产"""
        if project_id in self.projects:
            asset = {
                "id": str(uuid.uuid4()),
                "type": asset_type,
                "url": asset_url,
                "metadata": metadata or {},
                "created_at": datetime.now().isoformat()
            }
            
            if asset_type == "image":
                self.projects[project_id]["assets"]["images"].append(asset)
            elif asset_type == "video":
                self.projects[project_id]["assets"]["videos"].append(asset)
            else:
                self.projects[project_id]["assets"]["documents"].append(asset)
    
    async def complete_project(self, project_id: str):
        """完成项目"""
        if project_id in self.projects:
            self.projects[project_id]["current_stage"] = "completed"
            self.projects[project_id]["completed_at"] = datetime.now().isoformat()
    
    async def list_projects(self, limit: int = 10, offset: int = 0) -> List[Dict]:
        """列出所有项目"""
        projects = list(self.projects.values())
        # 按创建时间倒序
        projects.sort(key=lambda x: x["created_at"], reverse=True)
        return projects[offset:offset + limit]
    
    async def delete_project(self, project_id: str) -> bool:
        """删除项目"""
        if project_id in self.projects:
            del self.projects[project_id]
            if project_id in self.runners:
                del self.runners[project_id]
            return True
        return False

