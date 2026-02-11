import os
import sys
import subprocess
import shutil

def build():
    print(f">>> 开始构建零配置 Agent ({sys.platform})...")
    
    dist_name = "Agent_Windows" if sys.platform == 'win32' else "Agent_Linux"
    
    # 确保 pip install uiautomator2 pillow retry 已经执行
    
    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--onefile",
        "--console",
        "--name", dist_name,
        # 强制打包这些库，因为脚本里会用到，但 Agent 源码里可能没显式 import
        "--hidden-import", "uiautomator2",
        "--hidden-import", "retry",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL.Image",
        "--hidden-import", "requests",
        "--collect-all", "uiautomator2", # 收集所有相关文件
    ]

    sep = ";" if sys.platform == 'win32' else ":"
    
    # 1. 必须有 atx-agent (手机端固件)
    if os.path.exists("bin/atx-agent"):
        cmd.extend(["--add-data", f"bin/atx-agent{sep}."])
    else:
        print("错误：bin/atx-agent 不存在！无法实现离线功能")
        return

    # 2. Windows 必须有 adb.exe
    if sys.platform == 'win32':
        if os.path.exists("bin/adb.exe"):
            cmd.extend(["--add-binary", f"bin/adb.exe{sep}."])
        else:
            print("错误：bin/adb.exe 不存在")
            return

    cmd.append("agent.py")

    subprocess.check_call(cmd)
    print(f"\n>>> 构建完成！请将 dist/{dist_name} 发给用户即可。")

if __name__ == "__main__":
    # 简单的环境检查
    if not shutil.which("pyinstaller"):
        print("请先 pip install pyinstaller")
        sys.exit(1)
    build()