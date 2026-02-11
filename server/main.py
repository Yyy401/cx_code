# location: server/main.py
import os
import shutil
import json
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Body
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

app = FastAPI()

# --- 跨域配置 ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 核心路径配置 (新结构) ---
# SERVER_DIR: server/ 目录
SERVER_DIR = os.path.dirname(os.path.abspath(__file__))
# PROJECT_ROOT: 项目根目录 (server 的上一级)
PROJECT_ROOT = os.path.dirname(SERVER_DIR)

# 1. 测试脚本库 (位于项目根目录)
CASES_DIR = os.path.join(PROJECT_ROOT, "test_cases")
# 2. 静态资源 (Agent下载包，位于 server/static)
STATIC_DIR = os.path.join(SERVER_DIR, "static")
# 3. 前端网页 (位于 server/web)
TEMPLATE_DIR = os.path.join(SERVER_DIR, "web")

# 自动创建必要目录
for folder in [CASES_DIR, STATIC_DIR, TEMPLATE_DIR]:
    if not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)

# --- 请求模型 ---
class BatchDeleteRequest(BaseModel):
    filenames: List[str]

class FolderRequest(BaseModel):
    name: str

# --- 路由逻辑 ---

@app.get("/")
async def home():
    """返回前端主页"""
    index_path = os.path.join(TEMPLATE_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"error": "请将 index.html 放入 server/web/ 目录下"}

@app.get("/download/agent/{platform}")
async def download_agent(platform: str):
    """下载 Agent 执行文件"""
    filename = "agent.exe" if platform == "windows" else "Agent_Linux"
    file_path = os.path.join(STATIC_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, filename=filename)
    return {"error": "Agent 文件未编译或未放入 server/static 目录"}

@app.get("/api/scripts")
async def get_scripts():
    """获取脚本列表 (支持文件夹结构)"""
    result = []
    # 遍历 CASES_DIR
    for root, dirs, files in os.walk(CASES_DIR):
        for file in files:
            if file.endswith(".py") and file != "__init__.py":
                full_path = os.path.join(root, file)
                # 计算相对路径，例如: "桌面/t9.py" 或 "t1.py"
                rel_path = os.path.relpath(full_path, CASES_DIR)
                
                # 获取所在文件夹名称作为分类
                category = os.path.dirname(rel_path)
                if category == "":
                    category = "默认分类"
                
                # 获取文件修改时间
                stat = os.stat(full_path)
                
                result.append({
                    "name": os.path.basename(file),
                    "path": rel_path, # 前端用这个路径来请求内容
                    "category": category,
                    "size": stat.st_size,
                    "mtime": stat.st_mtime
                })
    return result

@app.get("/api/scripts/content")
async def get_script_content(path: str):
    """读取脚本内容"""
    safe_path = os.path.normpath(os.path.join(CASES_DIR, path))
    if not safe_path.startswith(CASES_DIR) or not os.path.exists(safe_path):
        return {"content": ""}
    
    try:
        with open(safe_path, 'r', encoding='utf-8') as f:
            return {"content": f.read()}
    except Exception as e:
        print(f"[Error] Read file failed: {e}")
        return {"content": ""}

@app.post("/api/scripts/upload")
async def upload_script(file: UploadFile = File(...), category: str = Form(...)):
    """上传脚本"""
    if category == "默认分类" or not category:
        category_path = CASES_DIR
    else:
        category_path = os.path.join(CASES_DIR, category)
        if not os.path.exists(category_path):
            os.makedirs(category_path)
        
    file_path = os.path.join(category_path, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"filename": file.filename, "category": category}

@app.post("/api/scripts/batch_delete")
async def batch_delete_scripts(req: BatchDeleteRequest):
    """批量删除"""
    deleted = []
    for rel_path in req.filenames:
        safe_path = os.path.normpath(os.path.join(CASES_DIR, rel_path))
        if not safe_path.startswith(CASES_DIR):
            continue
        
        if os.path.exists(safe_path):
            try:
                os.remove(safe_path)
                deleted.append(rel_path)
            except Exception as e:
                print(f"Delete failed: {e}")
    return {"deleted": deleted}

@app.post("/api/folders")
async def create_folder(req: FolderRequest):
    """创建文件夹"""
    safe_path = os.path.join(CASES_DIR, req.name)
    if not os.path.exists(safe_path):
        os.makedirs(safe_path)
        return {"status": "ok", "name": req.name}
    return {"status": "exists"}

@app.delete("/api/folders")
async def delete_folder(name: str):
    """删除文件夹 (必须为空)"""
    safe_path = os.path.join(CASES_DIR, name)
    if os.path.exists(safe_path):
        try:
            os.rmdir(safe_path) # 只能删除空文件夹，安全
            return {"status": "ok"}
        except OSError:
            return {"status": "error", "message": "文件夹不为空或无法删除"}
    return {"status": "not_found"}

if __name__ == "__main__":
    print(f"Server running at: http://localhost:8000")
    print(f"Cases Dir: {CASES_DIR}")
    uvicorn.run(app, host="0.0.0.0", port=8000)