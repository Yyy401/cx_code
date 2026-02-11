# location: agent/agent.py
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import os
import sys
import asyncio
import uuid
import time
import traceback
from concurrent.futures import ThreadPoolExecutor

# --- 配置 ---
MAX_WORKERS = 20
app = FastAPI()
executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExecuteRequest(BaseModel):
    script_content: str
    device_id: str

# --- 资源路径逻辑 (核心修改) ---
def get_resource_path(relative_path):
    """获取资源绝对路径 (兼容源码运行和 PyInstaller 打包)"""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def get_adb_path():
    """智能查找 ADB 路径"""
    # 1. 非 Windows 环境优先尝试系统命令
    if sys.platform != 'win32':
        import shutil
        system_adb = shutil.which("adb")
        if system_adb: return system_adb

    filename = "adb.exe" if sys.platform == 'win32' else "adb"
    
    # 2. 优先查找 bin 目录 (新结构 agent/bin/adb.exe)
    bundled_bin = get_resource_path(os.path.join("bin", filename))
    if os.path.exists(bundled_bin):
        return bundled_bin
    
    # 3. 兼容查找根目录
    bundled_root = get_resource_path(filename)
    if os.path.exists(bundled_root):
        return bundled_root
        
    return "adb" # 最后的尝试

ADB_CMD = get_adb_path()

def run_adb(args, device_id=None):
    """执行 ADB 命令"""
    cmd = [ADB_CMD]
    if device_id:
        cmd.extend(["-s", device_id])
    cmd.extend(args)
    
    # 防止 Windows 弹出黑框
    startupinfo = None
    if sys.platform == 'win32':
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
    result = subprocess.run(
        cmd, 
        capture_output=True, 
        text=True, 
        encoding='utf-8', 
        errors='ignore',
        startupinfo=startupinfo
    )
    return result

# --- 核心功能函数 ---

def check_and_install_atx(device_id):
    """检测并安装 atx-agent (修复路径查找)"""
    try:
        # 1. 检查是否已运行
        res = run_adb(["shell", "pidof", "atx-agent"], device_id)
        if res.stdout.strip():
            return True

        print(f"[{device_id}] Installing atx-agent...")
        
        # 2. 获取 atx-agent 本地路径
        atx_path = get_resource_path(os.path.join("bin", "atx-agent"))
        if not os.path.exists(atx_path):
            # 尝试回退到根目录查找
            atx_path = get_resource_path("atx-agent")
            if not os.path.exists(atx_path):
                print(f"Error: atx-agent not found in bin/ or root")
                return False

        # 3. 推送并启动
        run_adb(["push", atx_path, "/data/local/tmp/atx-agent"], device_id)
        run_adb(["shell", "chmod", "755", "/data/local/tmp/atx-agent"], device_id)
        
        # 后台启动
        subprocess.Popen(
            [ADB_CMD, "-s", device_id, "shell", "/data/local/tmp/atx-agent server -d"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        time.sleep(2) # 等待启动
        return True
    except Exception as e:
        print(f"Install ATX error: {e}")
        return False

def spawn_process_execution(script_content, device_id):
    """启动子进程执行脚本"""
    # 将脚本内容写入临时文件
    temp_name = f"temp_{uuid.uuid4().hex}.py"
    with open(temp_name, "w", encoding="utf-8") as f:
        f.write(script_content)
    
    try:
        # 启动子进程，并将 device_id 作为参数传入
        # 注意：这里调用的是当前的 python 解释器
        cmd = [sys.executable, temp_name, device_id]
        
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        
        return {
            "status": "PASS" if process.returncode == 0 else "FAIL",
            "stdout": process.stdout,
            "stderr": process.stderr
        }
    except Exception as e:
        return {
            "status": "ERROR",
            "stdout": "",
            "stderr": str(e)
        }
    finally:
        # 清理临时文件
        if os.path.exists(temp_name):
            os.remove(temp_name)

# --- API 接口 ---

@app.get("/devices")
async def list_devices():
    loop = asyncio.get_event_loop()
    res = await loop.run_in_executor(None, run_adb, ["devices"])
    lines = res.stdout.strip().split("\n")[1:]
    devices = []
    for line in lines:
        if "\tdevice" in line:
            device_id = line.split("\t")[0]
            devices.append({"id": device_id, "model": "Android"})
    return devices

@app.post("/run")
async def run_script(req: ExecuteRequest):
    loop = asyncio.get_event_loop()
    
    # 1. 检查环境
    is_ready = await loop.run_in_executor(executor, check_and_install_atx, req.device_id)
    if not is_ready:
        return {"status": "FAIL", "stdout": "", "stderr": "atx-agent 启动失败或文件丢失"}

    print(f"--- [Start] {req.device_id} (Process Mode) ---\n")
    
    # 2. 启动独立进程执行
    result = await loop.run_in_executor(executor, spawn_process_execution, req.script_content, req.device_id)
    
    print(f"--- [End] {req.device_id} ({result['status']}) ---\n")
    return result

# --- 程序入口 ---
if __name__ == "__main__":
    # 简单的端口防冲突逻辑
    port = 8001
    print(f"Agent running at: http://localhost:{port}")
    print(f"ADB Path: {ADB_CMD}")
    uvicorn.run(app, host="0.0.0.0", port=port)