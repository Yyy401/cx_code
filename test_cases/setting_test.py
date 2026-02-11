import uiautomator2 as u2
import argparse
import time
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--device", required=True)
args = parser.parse_args()

# 小米计算器包名
PKG_NAME = "com.miui.calculator"

try:
    d = u2.connect(args.device)
    d.unlock()

    # 1. 启动计算器
    print(f"Step 1: 启动小米计算器 {PKG_NAME}...")
    d.app_start(PKG_NAME)
    time.sleep(2)

    # --- 处理小米首次启动的“声明与条款”弹窗 ---
    if d(text="同意").exists:
        print("检测到隐私弹窗，点击同意...")
        d(text="同意").click()
        time.sleep(1)
    # ---------------------------------------

    # 2. 执行计算 1 + 2 =
    # 小米计算器的按钮 ID 通常是 btn_1_s, btn_plus_s 等，也可以用 text
    print("Step 2: 输入 1 + 2 =")
    
    # 使用 Text 查找更通用，防止 MIUI 版本不同 ID 变化
    d(text="1").click()
    d(contentDescription="加").click() # 小米计算器加号通常描述是"加"
    # 如果找不到描述，尝试 ID: com.miui.calculator:id/btn_plus_s
    if not d(contentDescription="加").exists:
         d(resourceId="com.miui.calculator:id/btn_plus_s").click()

    d(text="2").click()
    d(contentDescription="等于").click() # 或者 ID: btn_equal_s

    # 3. 验证结果
    print("Step 3: 验证结果...")
    
    # 小米计算器的结果通常显示在 result 区域
    # ID: com.miui.calculator:id/result
    result_obj = d(resourceId="com.miui.calculator:id/result")
    
    # 如果上面的 ID 找不到，有些版本是 txt_result
    if not result_obj.exists:
        result_obj = d(resourceIdMatches=".*result.*")

    if result_obj.exists:
        # 小米有时候显示 "= 3" 或者直接 "3"
        result_text = result_obj.get_text().replace("= ", "").strip()
        print(f"屏幕显示结果: {result_text}")
        
        if result_text == "3":
            print("✅ 测试通过: 1+2=3")
        else:
            print(f"❌ 结果错误: 预期 3，实际 {result_text}")
            sys.exit(1)
    else:
        print("❌ 无法找到结果显示区域")
        sys.exit(1)

except Exception as e:
    print(f"❌ 异常: {e}")
    sys.exit(1)
