import uiautomator2 as u2
import argparse
import sys
import time

def clean_popups(d):
    """
    显式清理弹窗的工具函数。
    这种方式比后台 Watcher 更安全，不会产生残留线程。
    """
    popups = ["同意", "允许", "始终允许", "我知道了", "下一步"]
    for text in popups:
        if d(text=text).exists(timeout=0.5):
            d(text=text).click()
            print(f"检测并清理了弹窗: {text}")

def run_test(device_id):
    d = None
    try:
        print(f"--- [Start] 正在连接设备: {device_id} ---")
        d = u2.connect(device_id)
        
        # 1. 设备基础状态自检
        d.unlock() # 如果屏幕锁了尝试解锁
        info = d.info
        print(f"设备信息: {info.get('productName')} (分辨率: {info.get('displayWidth')}x{info.get('displayHeight')})")

        # 2. 启动应用并处理初始弹窗
        pkg_name = "com.miui.calculator"
        print(f"正在启动: {pkg_name}")
        d.app_start(pkg_name, stop=True)
        
        # 启动后连续清理 2 次可能的协议弹窗
        clean_popups(d)
        time.sleep(1)
        clean_popups(d)

        # 3. 业务逻辑操作
        # 使用 wait() 确保页面加载，增强脚本稳定性
        if d(text="1").wait(timeout=5.0):
            print("页面加载成功，执行计算逻辑...")
            d(text="1").click()
            
            # 使用 resourceIdMatches 兼容不同版本的小米计算器
            plus_btn = d(resourceIdMatches=".*btn_plus.*") or d(description="加")
            plus_btn.click()
            
            d(text="2").click()
            
            equal_btn = d(resourceIdMatches=".*btn_equal.*") or d(description="等于")
            equal_btn.click()

            # 4. 验证结果
            time.sleep(1)
            result_view = d(resourceIdMatches=".*result.*")
            if result_view.exists:
                res_text = result_view.get_text().replace("= ", "").strip()
                print(f"计算验证结果: {res_text}")
                if res_text == "3":
                    print(f"✅ 设备 {device_id} 测试通过")
                else:
                    print(f"❌ 结果错误: 预期 3, 实际 {res_text}")
                    sys.exit(1)
        else:
            print("❌ 未能在规定时间内进入计算界面")
            sys.exit(1)

    except Exception as e:
        print(f"❌ 脚本异常: {e}")
        # 异常时截图
        if d:
            try:
                img_name = f"error_{device_id}.jpg"
                d.screenshot(img_name)
                print(f"📸 异常截图已保存: {img_name}")
            except: pass
        sys.exit(1)
    finally:
        # 5. 清理现场
        print(f"--- [End] 任务结束: {device_id} ---")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", required=True)
    args = parser.parse_args()
    run_test(args.device)