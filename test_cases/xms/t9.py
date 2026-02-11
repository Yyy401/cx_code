#!/usr/bin/env python3
# unlock_simple.py - 点亮屏幕并上滑解锁

import os
import time
import argparse  # 1. 引入参数解析库

def unlock_screen(device_id):
    """
    点亮屏幕并上滑解锁
    :param device_id: 设备ID
    """
    # 2. 构造带设备ID的 adb 命令前缀
    adb_prefix = "adb"
    if device_id:
        adb_prefix = f"adb -s {device_id}"
    
    print(f"[{device_id}] 1. 点亮屏幕...")
    
    # 方法1: 按电源键
    os.system(f"{adb_prefix} shell input keyevent 26")  # POWER
    time.sleep(1.0) # 稍微增加等待时间，防止反应慢
    
    # 检测屏幕是否亮起 (可选优化，这里保持简单)
    # 如果没亮，可能需要再次唤醒
    # os.system(f"{adb_prefix} shell input keyevent 224") # WAKEUP
    
    print(f"[{device_id}] 2. 上滑解锁...")
    
    # 获取屏幕尺寸 (确保针对特定设备获取)
    try:
        # 使用 popen 读取特定设备的输出
        with os.popen(f"{adb_prefix} shell wm size") as p:
            result = p.read().strip()
            
        if "x" in result:
            # Output format: "Physical size: 1080x2340"
            size = result.split(":")[-1].strip()
            w, h = map(int, size.split("x"))
        else:
            w, h = 1080, 2340
    except Exception as e:
        print(f"[{device_id}] 获取分辨率失败，使用默认值: {e}")
        w, h = 1080, 2340
    
    # 从底部向上滑动解锁
    center_x = w // 2
    start_y = int(h * 0.9)  # 从屏幕 90% 处开始
    end_y = int(h * 0.2)    # 滑动到 20% 处
    
    # 执行上滑
    os.system(f"{adb_prefix} shell input swipe {center_x} {start_y} {center_x} {end_y} 300")
    time.sleep(0.5)
    
    print(f"[{device_id}] ✅ 解锁指令已发送")

if __name__ == "__main__":
    # 3. 核心修改：解析命令行参数
    parser = argparse.ArgumentParser()
    # Agent 会传入 --device 参数，必须在这里接收
    parser.add_argument("--device", help="Device Serial Number", default="")
    args = parser.parse_args()
    
    # 将接收到的 device 传给函数
    unlock_screen(args.device)