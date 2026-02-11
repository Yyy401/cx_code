import uiautomator2 as u2
import argparse
import time
import sys

# --- 标准头部 ---
parser = argparse.ArgumentParser()
parser.add_argument("--device", required=True)
args = parser.parse_args()

try:
    print(f"Connecting to {args.device} (Xiaomi)...")
    d = u2.connect(args.device)
    
    # 1. 启动设置
    # 小米设置包名也是 com.android.settings
    print("Step 1: 启动设置...")
    d.app_start("com.android.settings")
    
    # 等待界面加载 (MIUI 标题栏 ID 通常是 action_bar_title)
    d(textMatches="设置|Settings").wait(timeout=5.0)

    # 2. 寻找 WLAN 入口
    # MIUI 主要是 "WLAN" 这个词
    print("Step 2: 寻找 WLAN 菜单...")
    wlan_entry = d(text="WLAN")
    
    if wlan_entry.exists:
        wlan_entry.click()
        print("已点击 WLAN")
    else:
        # 如果找不到，尝试滚动查找（虽然 WLAN 通常在最上面）
        print("首屏未找到，尝试滚动...")
        d(scrollable=True).scroll.to(text="WLAN")
        d(text="WLAN").click()

    # 3. 验证是否进入了详情页
    time.sleep(1)
    # MIUI 的详情页标题通常也叫 WLAN，或者包含 "开启 WLAN" 的开关
    # ID: com.android.settings:id/action_bar_title (旧版) 或 miuix:id/action_bar_title (新版)
    
    if d(text="WLAN").exists or d(text="开启 WLAN").exists:
        print("✅ 成功进入 WLAN 详情页")
        
        # 截图留证
        filename = f"mi_wlan_{int(time.time())}.jpg"
        d.screenshot(filename)
        print(f"📸 截图已保存: {filename}")
    else:
        print("❌ 未能进入 WLAN 页面")
        sys.exit(1)

except Exception as e:
    print(f"❌ 运行异常: {e}")
    sys.exit(1)
