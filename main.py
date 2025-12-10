#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Windows热键程序 - 鼠标侧键模拟游戏操作
当按下鼠标左侧第一个按键时，自动执行：两次右键 -> 一次左键（模拟人类操作）
"""

import time
import sys
import random
import threading
from pynput.mouse import Button, Controller, Listener

# 创建鼠标控制器
mouse = Controller()

# 鼠标监听器
mouse_listener = None

def execute_operation_sequence(trigger_time):
    """执行游戏操作序列"""
    try:
        # 计算从触发到开始执行的延迟
        execution_start = time.time()
        trigger_delay = execution_start - trigger_time
        
        start_time = time.time()
        timestamp = time.strftime('%H:%M:%S')
        print(f"\n[{timestamp}] ========== 开始执行操作序列 ==========")
        print(f"[{timestamp}] 触发延迟: {trigger_delay*1000:.2f}ms")
        
        # 操作序列：两次右键 -> 一次左键
        operations = [
            ("右键", Button.right),
            ("右键", Button.right),
            ("左键", Button.left)
        ]
        
        for i, (name, button) in enumerate(operations, 1):
            # 记录操作开始时间
            op_start = time.time()
            
            # 执行鼠标点击
            mouse.click(button)
            
            # 计算点击耗时
            click_duration = time.time() - op_start
            
            # 如果不是最后一个操作，添加随机延时（模拟人类操作）
            if i < len(operations):
                # 随机延时：100-300毫秒之间，模拟人类反应时间
                delay = random.uniform(0.1, 0.3)
                time.sleep(delay)
                
                print(f"[{timestamp}] 操作 {i}: 按下{name} (耗时: {click_duration*1000:.2f}ms) -> 延时: {delay*1000:.2f}ms")
            else:
                print(f"[{timestamp}] 操作 {i}: 按下{name} (耗时: {click_duration*1000:.2f}ms)")
        
        # 计算总耗时
        total_duration = time.time() - start_time
        print(f"[{timestamp}] ========== 操作序列完成 (总耗时: {total_duration*1000:.2f}ms) ==========")
        
    except Exception as e:
        print(f"[{time.strftime('%H:%M:%S')}] 操作失败: {e}")

def on_mouse_click(x, y, button, pressed):
    """鼠标点击事件处理 - 检测侧键"""
    # 检测鼠标左侧第一个按键（通常是Button.x1）
    # 雷蛇鼠标的侧键通常是x1（第一个）和x2（第二个）
    if pressed and button == Button.x1:
        # 记录触发时间
        trigger_time = time.time()
        # 在独立线程中执行操作，避免阻塞事件处理
        # 添加极小的延迟（5ms）确保事件完全处理，避免冲突
        def delayed_execute():
            time.sleep(0.005)  # 5毫秒延迟
            execute_operation_sequence(trigger_time)
        
        thread = threading.Thread(target=delayed_execute)
        thread.daemon = True  # 设置为守护线程
        thread.start()

def main():
    """主函数"""
    global mouse_listener
    
    print("=" * 50)
    print("鼠标侧键游戏操作模拟程序")
    print("=" * 50)
    print("程序已启动，按下鼠标左侧第一个按键将执行：")
    print("  1. 按下右键")
    print("  2. 按下右键")
    print("  3. 按下左键")
    print("按Ctrl+C退出程序")
    print("=" * 50)
    print()
    
    try:
        # 创建鼠标监听器
        mouse_listener = Listener(on_click=on_mouse_click)
        mouse_listener.start()
        
        print("鼠标监听已启动！")
        print("正在监听鼠标左侧第一个按键（Button.x1）...")
        print("如果按键无响应，请运行 detect_mouse_button.py 检测正确的按键代码\n")
        
        # 保持程序运行
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
            
    except Exception as e:
        print(f"\n错误: {e}")
        print("提示: 如果遇到权限问题，请尝试以管理员权限运行程序")
        return
    finally:
        if mouse_listener:
            mouse_listener.stop()
        print("\n程序已退出")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序已退出")
        sys.exit(0)
    except Exception as e:
        print(f"\n程序错误: {e}")
        print("提示: 请确保已安装pynput库: pip install pynput")
        sys.exit(1)

