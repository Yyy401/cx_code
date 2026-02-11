import uiautomator2 as u2
import argparse
import time
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--device", required=True)
args = parser.parse_args()

try:
    d = u2.connect(args.device)
    
    # 1. 启动相机
    print("Step 1: 启动小米相机...")
    d.app_start("com.android.camera")
    time.sleep(2)

    # --- 处理首次启动权限弹窗 ---
    # 可能会问位置权限、存储权限
    if d(text="允许").exists:
        print("检测到权限申请，全部允许...")
        # 循环点击允许，直到没有弹窗
        while d(text="允许").exists:
            d(text="允许").click()
            time.sleep(0.5)
    # -------------------------

    # 2. 寻找快门并拍照
    print("Step 2: 寻找快门...")
    
    # 小米相机经典的快门 ID
    shutter = d(resourceId="com.android.camera:id/v9_shutter_button_internal")
    
    if not shutter.exists:
        print("未找到 v9_shutter ID，尝试通过 content-desc 查找...")
        # 尝试通过描述找
        shutter = d(description="拍照") # 中文系统
        if not shutter.exists:
             shutter = d(description="Shutter button") # 英文系统

    if shutter.exists:
        print("找到快门按钮，开始连拍 3 张...")
        for i in range(3):
            shutter.click()
            print(f"📸 咔嚓 {i+1}")
            # 小米相机拍照后可能有动画，稍微等一下
            time.sleep(1.5)
            
        print("✅ 拍照完成")
    else:
        print("⚠️ 未找到快门按钮，尝试使用物理音量键拍照...")
        # 很多小米手机默认音量键就是快门
        d.press("volume_down")
        time.sleep(1)
        print("📸 物理按键触发完成")

    # 3. 退出
    d.press("home")

except Exception as e:
    print(f"❌ 异常: {e}")
    sys.exit(1)
