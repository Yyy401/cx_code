import uiautomator2 as u2
import argparse
import time
import sys

# --- 1. 接收平台传来的设备ID ---
parser = argparse.ArgumentParser()
parser.add_argument("--device", required=True)
args = parser.parse_args()

# --- 2. 连接设备 ---
try:
    print(f"Connecting to {args.device}...")
    d = u2.connect(args.device)
    
    # 唤醒屏幕并解锁 (可选)
    d.screen_on()
    d.unlock() 
    
    print("设备连接成功:", d.info.get('productName'))

    # --- 3. 业务逻辑: 打开设置 -> 滑动 -> 截图 ---
    print("启动设置...")
    d.app_start("com.android.settings")
    time.sleep(2) # 等待启动
    
    print("执行滑动测试...")
    d.swipe_ext("up", scale=0.5)
    time.sleep(1)
    
    print("执行截图...")
    # 截图文件名最好不要包含特殊字符
    d.screenshot("step1_settings.jpg")
    
    # --- 4. 验证 (断言) ---
    # 检查当前包名是否还在设置里
    current_app = d.app_current()
    if current_app['package'] == "com.android.settings":
        print("✅ 测试通过: 成功停留在设置界面")
    else:
        print(f"❌ 测试失败: 当前界面是 {current_app['package']}")
        sys.exit(1) # 返回非0状态码，平台会标记为 FAIL

except Exception as e:
    print(f"❌ 发生异常: {e}")
    sys.exit(1)