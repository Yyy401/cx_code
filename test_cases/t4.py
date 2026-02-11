#!/usr/bin/env python3
# t4.py - 启动微信 (修复版)

import os
import time
import argparse
import sys
import subprocess  # 引入 subprocess 用于捕获输出

def run_task(device_id):
    """
    通过包名直接启动微信，并检测是否真正成功
    """
    adb_prefix = "adb"
    if device_id:
        adb_prefix = f"adb -s {device_id}"
    
    print(f"[{device_id}] 1. 唤醒屏幕...")
    os.system(f"{adb_prefix} shell input keyevent 224")
    time.sleep(0.5)

    print(f"[{device_id}] 2. 启动微信...")
    
    # --- 修改点 1: 使用 subprocess.run 替代 os.system ---
    # 这样我们要获取 adb 返回的具体文字内容，而不是仅仅获取一个状态码
    cmd = f"{adb_prefix} shell am start -W -n com.tencent.mm/.ui.LauncherUI"
    # -W 参数意味着等待启动完成，能更准确获取结果
    
    try:
        # capture_output=True 表示捕获标准输出和错误输出
        # text=True 表示以字符串形式处理，而不是字节
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        output = result.stdout + result.stderr  # 把所有输出拼起来检查
        
        # --- 修改点 2: 检查输出中是否有错误关键字 ---
        # 如果手机上没有安装应用，通常会返回 "Error: Activity class ... does not exist"
        # 或者 "does not exist"
        if "Error" in output or "does not exist" in output:
            print(f"[{device_id}] -> ❌ 启动失败，检测到错误信息：")
            print(output.strip()) # 打印具体的 ADB 报错给用户看
            
            # --- 修改点 3: 关键！主动报错退出 ---
            # sys.exit(1) 会返回非0状态码，平台就会显示红色的 FAIL 和打叉
            sys.exit(1) 
            
        else:
            print(f"[{device_id}] -> 🚀 启动指令已发送")
            print(output.strip()) # 也可以打印一下正常日志

    except Exception as e:
        print(f"[{device_id}] -> ❌ 执行异常: {str(e)}")
        sys.exit(1)

    # 稍微等待一下
    time.sleep(2)
    
    # 只有上面没有 sys.exit(1)，才会运行到这里
    print(f"[{device_id}] ✅ 任务完成，微信已在前台运行")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", help="Device Serial Number", default="")
    args = parser.parse_args()
    
    run_task(args.device)