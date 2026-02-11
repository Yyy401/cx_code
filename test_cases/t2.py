#!/usr/bin/env python3
# control_center.py - 下拉控制中心并收起

import os
import time
import argparse

def run_task(device_id):
    """
    下拉控制中心并收起
    """
    # 1. 设置 ADB 命令前缀
    adb_prefix = "adb"
    if device_id:
        adb_prefix = f"adb -s {device_id}"
    
    print(f"[{device_id}] 1. 获取屏幕尺寸...")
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

    # 计算坐标
    center_x = w // 2
    top_y = 10              # 屏幕最顶端
    bottom_y = int(h * 0.6) # 往下滑动到 60% 的位置
    
    print(f"[{device_id}] 2. 下拉控制中心...")
    # 从顶部往下滑
    os.system(f"{adb_prefix} shell input swipe {center_x} {top_y} {center_x} {bottom_y} 400")
    
    # 停留查看
    time.sleep(2)
    
    print(f"[{device_id}] 3. 上滑收起...")
    # 从中下部往上滑
    os.system(f"{adb_prefix} shell input swipe {center_x} {bottom_y} {center_x} {top_y} 300")
    
    time.sleep(1)
    print(f"[{device_id}] ✅ 动作完成")

if __name__ == "__main__":
    # 解析命令行参数，确保支持平台的多设备并行
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", help="Device Serial Number", default="")
    args = parser.parse_args()
    
    run_task(args.device)