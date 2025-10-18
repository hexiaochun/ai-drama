// AI短剧平台前端交互脚本

const API_BASE = 'http://localhost:8000';
let currentProject = null;
let currentStage = 'art_style';

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    setupFileUpload();
    setupStageNavigation();
});

// 设置文件上传
function setupFileUpload() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    
    // 点击上传
    fileInput.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        if (file) {
            const text = await file.text();
            document.getElementById('novel-input').value = text;
        }
    });
    
    // 拖拽上传
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', async (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const file = e.dataTransfer.files[0];
        if (file && (file.name.endsWith('.txt') || file.name.endsWith('.md'))) {
            const text = await file.text();
            document.getElementById('novel-input').value = text;
        } else {
            alert('请上传 .txt 或 .md 格式的文件');
        }
    });
}

// 设置阶段导航
function setupStageNavigation() {
    const tabs = document.querySelectorAll('.stage-tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const stage = tab.dataset.stage;
            switchStage(stage);
        });
    });
}

// 切换阶段
function switchStage(stage) {
    currentStage = stage;
    
    // 更新标签样式
    document.querySelectorAll('.stage-tab').forEach(tab => {
        tab.classList.remove('active');
        if (tab.dataset.stage === stage) {
            tab.classList.add('active');
        }
    });
    
    // 加载该阶段的消息和预览
    loadStageMessages(stage);
}

// 开始项目
async function startProject() {
    const projectName = document.getElementById('project-name').value;
    const novelText = document.getElementById('novel-input').value;
    
    if (!projectName) {
        alert('请输入项目名称');
        return;
    }
    
    if (!novelText) {
        alert('请输入或上传小说内容');
        return;
    }
    
    try {
        // 创建项目
        const createRes = await fetch(`${API_BASE}/api/projects/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                project_name: projectName,
                novel_text: novelText
            })
        });
        
        const createData = await createRes.json();
        
        if (!createData.success) {
            throw new Error('创建项目失败');
        }
        
        currentProject = createData.project;
        
        // 开始制作
        const startRes = await fetch(`${API_BASE}/api/projects/${currentProject.id}/start`, {
            method: 'POST'
        });
        
        const startData = await startRes.json();
        
        if (!startData.success) {
            throw new Error('启动制作失败');
        }
        
        // 切换到制作界面
        document.getElementById('initial-view').classList.add('hidden');
        document.getElementById('production-view').classList.remove('hidden');
        
        // 显示第一条AI消息
        addMessage(startData.response, 'ai');
        document.getElementById('loading').classList.add('hidden');
        
    } catch (error) {
        console.error('启动项目失败:', error);
        alert('启动项目失败: ' + error.message);
    }
}

// 发送消息
async function sendMessage() {
    const userInput = document.getElementById('user-input');
    const message = userInput.value.trim();
    
    if (!message) {
        return;
    }
    
    if (!currentProject) {
        alert('请先创建项目');
        return;
    }
    
    // 显示用户消息
    addMessage(message, 'user');
    userInput.value = '';
    
    // 显示加载状态
    const loading = document.getElementById('loading');
    loading.classList.remove('hidden');
    
    try {
        const res = await fetch(`${API_BASE}/api/projects/${currentProject.id}/message`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                project_id: currentProject.id,
                message: message,
                stage: currentStage
            })
        });
        
        const data = await res.json();
        
        if (!data.success) {
            throw new Error('发送消息失败');
        }
        
        // 显示AI回复
        addMessage(data.response, 'ai');
        
    } catch (error) {
        console.error('发送消息失败:', error);
        alert('发送消息失败: ' + error.message);
    } finally {
        loading.classList.add('hidden');
    }
}

// 确认阶段
async function confirmStage() {
    if (!currentProject) {
        alert('请先创建项目');
        return;
    }
    
    if (!confirm(`确认完成【${getStageName(currentStage)}】阶段，进入下一阶段？`)) {
        return;
    }
    
    const loading = document.getElementById('loading');
    loading.classList.remove('hidden');
    
    try {
        const res = await fetch(
            `${API_BASE}/api/projects/${currentProject.id}/stage/${currentStage}/confirm`,
            { method: 'POST' }
        );
        
        const data = await res.json();
        
        if (!data.success) {
            throw new Error('确认阶段失败');
        }
        
        if (data.completed) {
            // 全部完成
            alert('🎉 ' + data.message);
            // 可以跳转到导出页面
        } else {
            // 进入下一阶段
            currentStage = data.next_stage;
            
            // 更新当前阶段标签为已完成
            document.querySelectorAll('.stage-tab').forEach(tab => {
                if (tab.classList.contains('active')) {
                    tab.classList.remove('active');
                    tab.classList.add('completed');
                }
            });
            
            // 切换到下一阶段
            switchStage(data.next_stage);
            
            // 显示下一阶段的欢迎消息
            addMessage(data.response, 'ai');
        }
        
    } catch (error) {
        console.error('确认阶段失败:', error);
        alert('确认阶段失败: ' + error.message);
    } finally {
        loading.classList.add('hidden');
    }
}

// 添加消息到聊天面板
function addMessage(text, type) {
    const chatPanel = document.getElementById('chat-panel');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    messageDiv.textContent = text;
    
    chatPanel.appendChild(messageDiv);
    chatPanel.scrollTop = chatPanel.scrollHeight;
}

// 加载阶段消息
async function loadStageMessages(stage) {
    if (!currentProject) return;
    
    const chatPanel = document.getElementById('chat-panel');
    chatPanel.innerHTML = '';
    
    // 从项目数据中加载该阶段的消息
    try {
        const res = await fetch(`${API_BASE}/api/projects/${currentProject.id}/status`);
        const data = await res.json();
        
        if (data.success && data.project.stages[stage].messages) {
            data.project.stages[stage].messages.forEach(msg => {
                addMessage(msg.user, 'user');
                addMessage(msg.ai, 'ai');
            });
        }
    } catch (error) {
        console.error('加载消息失败:', error);
    }
}

// 获取阶段名称
function getStageName(stage) {
    const names = {
        'art_style': '美术风格分析',
        'character': '角色设计',
        'storyboard': '分镜脚本',
        'scene': '场景绘制'
    };
    return names[stage] || stage;
}

// 回车发送消息
document.addEventListener('DOMContentLoaded', () => {
    const userInput = document.getElementById('user-input');
    if (userInput) {
        userInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
    }
});

