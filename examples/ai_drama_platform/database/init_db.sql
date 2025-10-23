-- AI短剧平台数据库初始化脚本
-- 创建数据库表结构

-- 项目表
CREATE TABLE IF NOT EXISTS projects (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    novel_text TEXT,
    status VARCHAR(50) DEFAULT 'created',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- 创建项目表索引
CREATE INDEX IF NOT EXISTS idx_projects_created_at ON projects(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status);

-- 阶段数据表
CREATE TABLE IF NOT EXISTS project_stages (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(255) NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    stage_name VARCHAR(50) NOT NULL,  -- art_style, character, storyboard, scene
    status VARCHAR(50) DEFAULT 'pending',  -- pending, in_progress, completed
    data JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(project_id, stage_name)
);

-- 创建阶段表索引
CREATE INDEX IF NOT EXISTS idx_stages_project_id ON project_stages(project_id);
CREATE INDEX IF NOT EXISTS idx_stages_stage_name ON project_stages(stage_name);

-- 消息历史表（用于存储对话记录）
CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(255) NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    stage_name VARCHAR(50) NOT NULL,
    role VARCHAR(20) NOT NULL,  -- user, assistant
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建消息表索引
CREATE INDEX IF NOT EXISTS idx_messages_project_id ON messages(project_id);
CREATE INDEX IF NOT EXISTS idx_messages_stage_name ON messages(stage_name);
CREATE INDEX IF NOT EXISTS idx_messages_created_at ON messages(created_at DESC);

-- 资产表（存储生成的图片、视频等）
CREATE TABLE IF NOT EXISTS assets (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(255) NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    stage_name VARCHAR(50) NOT NULL,
    asset_type VARCHAR(50) NOT NULL,  -- image, video, text
    asset_url TEXT,
    asset_data JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '{}'::jsonb
);

-- 创建资产表索引
CREATE INDEX IF NOT EXISTS idx_assets_project_id ON assets(project_id);
CREATE INDEX IF NOT EXISTS idx_assets_type ON assets(asset_type);
CREATE INDEX IF NOT EXISTS idx_assets_created_at ON assets(created_at DESC);

-- 创建更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为项目表创建更新时间触发器
DROP TRIGGER IF EXISTS update_projects_updated_at ON projects;
CREATE TRIGGER update_projects_updated_at
    BEFORE UPDATE ON projects
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 为阶段表创建更新时间触发器
DROP TRIGGER IF EXISTS update_stages_updated_at ON project_stages;
CREATE TRIGGER update_stages_updated_at
    BEFORE UPDATE ON project_stages
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 插入一些测试数据（可选）
-- INSERT INTO projects (id, name, status) VALUES 
-- ('test-project-001', '测试项目', 'created');

COMMENT ON TABLE projects IS '项目主表';
COMMENT ON TABLE project_stages IS '项目阶段表';
COMMENT ON TABLE messages IS '对话消息历史表';
COMMENT ON TABLE assets IS '项目资产表（图片、视频等）';

