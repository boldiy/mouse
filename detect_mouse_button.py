#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
鼠标按键检测程序
用于检测雷蛇鼠标侧键的按键代码
"""

from pynput import mouse
import sys

def on_click(x, y, button, pressed):
    """鼠标点击事件处理"""
    if pressed:
        button_name = str(button)
        print(f"\n检测到鼠标按键按下:")
        print(f"  位置: ({x}, {y})")
        print(f"  按键名称: {button_name}")
        print(f"  按键代码: {button}")
        print(f"\n请按这个按键来测试是否是您要使用的侧键")
        print("按ESC键退出检测程序\n")

def on_scroll(x, y, dx, dy):
    """鼠标滚轮事件（用于测试）"""
    pass

def main():
    """主函数"""
    print("=" * 60)
    print("鼠标按键检测程序")
    print("=" * 60)
    print("请按下您想要使用的鼠标侧键（左侧第一个按键）")
    print("程序会显示按键信息")
    print("按ESC键退出程序")
    print("=" * 60)
    print()
    
    # 创建鼠标监听器
    listener = mouse.Listener(
        on_click=on_click,
        on_scroll=on_scroll
    )
    
    try:
        listener.start()
        print("监听已启动，请按下鼠标侧键...\n")
        
        # 等待用户输入ESC
        input("按回车键退出程序...\n")
    except KeyboardInterrupt:
        print("\n程序已退出")
    finally:
        listener.stop()

if __name__ == "__main__":
    main()

