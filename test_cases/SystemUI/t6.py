#!/usr/bin/env python3
# bluetooth_toggle.py - 打开蓝牙设置，点击开关，回桌面

import os
import time
import argparse

def run_task(device_id):
    """
    打开蓝牙设置 -> 点击开关 -> 回桌面
    """
    # 1. 设置 ADB 命令前缀
    adb_prefix = "adb"
    if device_id:
        adb_prefix = f"adb -s {device_id}"
    
    print(f"[{device_id}] 1. 获取屏幕尺寸(用于计算开关位置)...")
    try:
        with os.popen(f"{adb_prefix} shell wm size") as p:
            result = p.read().strip()
        if "x" in result:
            size = result.split(":")[-1].strip()
            w, h = map(int, size.split("x"))
        else:
            w, h = 1080, 2340
    except:
        w, h = 1080, 2340

    print(f"[{device_id}] 2. 启动蓝牙设置页面...")
    # 直接使用 Intent 跳转，比点击图标更稳定
    os.system(f"{adb_prefix} shell am start -a android.settings.BLUETOOTH_SETTINGS")
    time.sleep(1.5) # 等待页面加载
    
    print(f"[{device_id}] 3. 点击蓝牙开关...")
    # 估算开关位置：通常在屏幕右侧(85%)，顶部下方一点(大约在 ActionBar 下面，假设高度 15%-20% 处)
    # 你可能需要根据具体机型微调 switch_y 的比例
    switch_x = int(w * 0.85) 
    switch_y = int(h * 0.18) 
    
    # 点击坐标
    os.system(f"{adb_prefix} shell input tap {switch_x} {switch_y}")
    time.sleep(1)
    
    print(f"[{device_id}] 4. 返回桌面...")
    # KEYCODE_HOME = 3
    os.system(f"{adb_prefix} shell input keyevent 3")
    
    time.sleep(0.5)
    print(f"[{device_id}] ✅ 任务完成")

if __name__ == "__main__":
    # 解析命令行参数
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", help="Device Serial Number", default="")
    args = parser.parse_args()
    
    run_task(args.device)