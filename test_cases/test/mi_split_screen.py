import uiautomator2 as u2
import argparse
import sys
import time

def run_task(device_id):
    d = None
    try:
        print(f"--- [Start] 强化点击分屏测试: {device_id} ---")
        d = u2.connect(device_id)
        d.unlock()

        # 1. 环境准备：确保应用都在后台
        apps = ["com.ss.android.ugc.aweme", "com.tencent.mm"]
        for pkg in apps:
            d.app_start(pkg)
            time.sleep(3)
            d.press("home")

        # 2. 进入最近任务并触发第一个应用分屏
        d.press("recent")
        time.sleep(2)
        
        # 定位并长按首张卡片
        w, h = d.window_size()
        cards = d(resourceIdMatches=".*(task_view|snapshot).*")
        if cards.exists:
            cards[0].long_click(duration=1.5)
        else:
            d.long_click(w * 0.5, h * 0.4, duration=1.5)
        
        time.sleep(1.5)

        # 3. 点击你提供的精准分屏按钮 ID
        split_btn = d(resourceId="com.miui.home:id/menu_item_multi_window_container")
        if split_btn.exists:
            split_btn.click()
            print("✅ 已点击分屏按钮，第一个应用已分屏")
        else:
            print("❌ 未发现分屏按钮")
            sys.exit(1)

        # 4. 关键步骤：点击屏幕中心以选择第二个应用进行合并
        # 当第一个应用分屏后，下半屏通常会显示最近任务列表
        # 直接点击下半屏的中心位置，通常就能选中第二个应用
        print("步骤: 点击下半屏中心以合并第二个应用")
        time.sleep(2) # 等待分屏动画彻底完成
        
        # 点击屏幕下半部分的中心点 (x=50%, y=75%)
        # 这样可以直接触发系统对当前显示在下方的第一个卡片的点击
        d.click(w * 0.5, h * 0.75) 
        
        # 5. 补救逻辑：如果点击坐标没反应，再尝试点击一次卡片元素
        time.sleep(1)
        next_cards = d(resourceIdMatches=".*(task_view|snapshot).*")
        if next_cards.exists:
            print("检测到残留卡片，执行元素点击...")
            next_cards[0].click()

        print(f"✅ 设备 {device_id} 分屏合并指令执行完毕")

    except Exception as e:
        print(f"❌ 运行异常: {e}")
        sys.exit(1)
    finally:
        print(f"--- [End] {device_id} 任务结束 ---")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", required=True)
    args = parser.parse_args()
    run_task(args.device)