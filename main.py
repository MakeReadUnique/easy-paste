# -*- coding: utf-8 -*-
"""ClipExport 主程序入口 - PyQt6版本"""
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tray_app import TrayApp
from settings import Settings
import keyboard


class TrayAppWithHotkey(TrayApp):
    """带全局快捷键的托盘应用"""

    def __init__(self):
        super().__init__()
        self.hotkey_registered = False

    def register_hotkey(self):
        """注册全局快捷键"""
        try:
            # 取消之前的注册
            if self.hotkey_registered:
                try:
                    keyboard.unhook_all()
                except:
                    pass

            hotkey = self.settings.get_hotkey()

            # 转换快捷键格式 (Ctrl+Shift+E -> ctrl+shift+e)
            hotkey_normalized = hotkey.lower().replace('+', '+')

            # 注册新的快捷键
            keyboard.add_hotkey(hotkey_normalized, self.export_clipboard)
            self.hotkey_registered = True
            print(f"快捷键已注册: {hotkey}")

        except Exception as e:
            print(f"快捷键注册失败: {e}")
            # 使用备用方法
            self._register_fallback_hotkey()

    def _register_fallback_hotkey(self):
        """备用快捷键注册方法"""
        try:
            keyboard.add_hotkey('ctrl+shift+e', self.export_clipboard)
            self.hotkey_registered = True
            print("使用默认快捷键: Ctrl+Shift+E")
        except Exception as e:
            print(f"备用快捷键也注册失败: {e}")

    def setup_tray(self):
        """设置系统托盘"""
        super().setup_tray()
        # 注册全局快捷键
        self.register_hotkey()

    def run(self):
        """运行应用"""
        # 显示启动提示
        self._show_message(
            "ClipExport",
            f"程序已启动\n快捷键: {self.settings.get_hotkey()}"
        )

        # 保持程序运行
        try:
            while True:
                # 使用keyboard模块时需要保持监听
                keyboard.wait()
        except KeyboardInterrupt:
            pass
        except Exception:
            # 如果keyboard.wait()失败，使用其他方式保持运行
            import time
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                pass


def main():
    """主函数"""
    print("=" * 50)
    print("ClipExport - 剪贴板导出工具 (PyQt6版)")
    print("=" * 50)
    print("功能说明:")
    print("  - 系统托盘运行")
    print("  - 支持文本和图片导出")
    print("  - 全局快捷键触发导出")
    print("  - 右键托盘图标设置快捷键")
    print("=" * 50)

    app = TrayAppWithHotkey()

    # 设置退出时的清理
    import atexit
    atexit.register(lambda: keyboard.unhook_all() if 'keyboard' in dir() else None)

    app.run()


if __name__ == "__main__":
    main()
