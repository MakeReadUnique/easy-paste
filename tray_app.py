# -*- coding: utf-8 -*-
"""系统托盘应用模块"""
import os
import sys
from datetime import datetime
from PyQt6.QtWidgets import (
    QSystemTrayIcon, QMenu, QDialog, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QCheckBox,
    QMessageBox, QApplication
)
from PyQt6.QtCore import Qt, QTimer, QObject, pyqtSignal
from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor

from clipboard_util import ClipboardUtil
from settings import Settings


class SettingsDialog(QDialog):
    """设置对话框"""

    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.init_ui()
        self.load_settings()

    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("设置")
        self.setMinimumWidth(400)
        layout = QVBoxLayout()

        # 快捷键设置
        hotkey_layout = QHBoxLayout()
        hotkey_layout.addWidget(QLabel("快捷键:"))
        self.hotkey_edit = QLineEdit()
        self.hotkey_edit.setPlaceholderText("例如: Ctrl+Shift+E")
        self.hotkey_edit.setReadOnly(True)
        hotkey_layout.addWidget(self.hotkey_edit)

        # 录制按钮
        self.record_btn = QPushButton("录制")
        self.record_btn.setCheckable(True)
        self.record_btn.clicked.connect(self.toggle_record)
        hotkey_layout.addWidget(self.record_btn)
        layout.addLayout(hotkey_layout)

        # 导出目录
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("导出目录:"))
        self.dir_edit = QLineEdit()
        self.dir_edit.setReadOnly(True)
        dir_layout.addWidget(self.dir_edit)

        self.browse_btn = QPushButton("浏览")
        self.browse_btn.clicked.connect(self.browse_dir)
        dir_layout.addWidget(self.browse_btn)
        layout.addLayout(dir_layout)

        # 通知设置
        self.notify_checkbox = QCheckBox("导出后显示通知")
        layout.addWidget(self.notify_checkbox)

        # 按钮
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save_settings)
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def load_settings(self):
        """加载设置"""
        self.hotkey_edit.setText(self.settings.get_hotkey())
        self.dir_edit.setText(self.settings.get_export_dir())
        self.notify_checkbox.setChecked(self.settings.get_show_notification())

    def save_settings(self):
        """保存设置"""
        self.settings.set_hotkey(self.hotkey_edit.text())
        self.settings.set_export_dir(self.dir_edit.text())
        self.settings.set_show_notification(self.notify_checkbox.isChecked())
        self.accept()

    def toggle_record(self):
        """切换录制状态"""
        if self.record_btn.isChecked():
            self.record_btn.setText("按ESC取消")
            self.hotkey_edit.clear()
            # 安装事件过滤器来捕获按键
            self.key_captured = []
            self.installEventFilter(self)
        else:
            self.removeEventFilter(self)
            self.record_btn.setText("录制")

    def eventFilter(self, obj, event):
        """事件过滤器 - 捕获按键"""
        if event.type() == event.Type.KeyPress:
            if event.key() == Qt.Key.Key_Escape:
                self.record_btn.setChecked(False)
                self.toggle_record()
                self.hotkey_edit.setText(self.settings.get_hotkey())
                return True

            key = event.key()
            modifiers = event.modifiers()

            keys = []
            if modifiers & Qt.KeyboardModifier.ControlModifier:
                keys.append("Ctrl")
            if modifiers & Qt.KeyboardModifier.ShiftModifier:
                keys.append("Shift")
            if modifiers & Qt.KeyboardModifier.AltModifier:
                keys.append("Alt")

            # 转换按键名称
            key_name = {
                Qt.Key.Key_A: "A", Qt.Key.Key_B: "B", Qt.Key.Key_C: "C",
                Qt.Key.Key_D: "D", Qt.Key.Key_E: "E", Qt.Key.Key_F: "F",
                Qt.Key.Key_G: "G", Qt.Key.Key_H: "H", Qt.Key.Key_I: "I",
                Qt.Key.Key_J: "J", Qt.Key.Key_K: "K", Qt.Key.Key_L: "L",
                Qt.Key.Key_M: "M", Qt.Key.Key_N: "N", Qt.Key.Key_O: "O",
                Qt.Key.Key_P: "P", Qt.Key.Key_Q: "Q", Qt.Key.Key_R: "R",
                Qt.Key.Key_S: "S", Qt.Key.Key_T: "T", Qt.Key.Key_U: "U",
                Qt.Key.Key_V: "V", Qt.Key.Key_W: "W", Qt.Key.Key_X: "X",
                Qt.Key.Key_Y: "Y", Qt.Key.Key_Z: "Z",
                Qt.Key.Key_0: "0", Qt.Key.Key_1: "1", Qt.Key.Key_2: "2",
                Qt.Key.Key_3: "3", Qt.Key.Key_4: "4", Qt.Key.Key_5: "5",
                Qt.Key.Key_6: "6", Qt.Key.Key_7: "7", Qt.Key.Key_8: "8",
                Qt.Key.Key_9: "9",
                Qt.Key.Key_F1: "F1", Qt.Key.Key_F2: "F2", Qt.Key.Key_F3: "F3",
                Qt.Key.Key_F4: "F4", Qt.Key.Key_F5: "F5", Qt.Key.Key_F6: "F6",
                Qt.Key.Key_F7: "F7", Qt.Key.Key_F8: "F8", Qt.Key.Key_F9: "F9",
                Qt.Key.Key_F10: "F10", Qt.Key.Key_F11: "F11", Qt.Key.Key_F12: "F12",
            }.get(key)

            if key_name:
                keys.append(key_name)
                self.hotkey_edit.setText("+".join(keys))
                self.record_btn.setChecked(False)
                self.toggle_record()

            return True

        return super().eventFilter(obj, event)

    def browse_dir(self):
        """浏览目录"""
        dir_path = QFileDialog.getExistingDirectory(
            self, "选择导出目录", self.dir_edit.text()
        )
        if dir_path:
            self.dir_edit.setText(dir_path)


class TrayApp(QObject):
    """系统托盘应用"""

    # 信号：在主线程中执行导出
    export_signal = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

        self.settings = Settings()
        self.tray_icon = None
        self.hotkey_registered = False  # 初始化快捷键注册状态

        # 连接信号到主线程的导出方法
        self.export_signal.connect(self._do_export)

        self.setup_tray()

    def create_icon(self):
        """创建托盘图标"""
        # 创建一个简单的图标
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 绘制圆形背景
        painter.setBrush(QColor(66, 133, 244))  # 蓝色
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(4, 4, 56, 56)

        # 绘制剪贴板图标（简化为矩形）
        painter.setBrush(QColor(255, 255, 255))
        painter.drawRect(18, 14, 28, 36)
        painter.setBrush(QColor(66, 133, 244))
        painter.drawRect(22, 18, 20, 4)
        painter.drawRect(22, 26, 20, 4)
        painter.drawRect(22, 34, 20, 4)

        painter.end()

        return QIcon(pixmap)

    def setup_tray(self):
        """设置系统托盘"""
        self.tray_icon = QSystemTrayIcon(self.create_icon(), self.app)

        # 创建菜单
        menu = QMenu()

        # 导出操作
        export_action = QAction("导出剪贴板", menu)
        export_action.triggered.connect(self.export_clipboard)
        menu.addAction(export_action)

        menu.addSeparator()

        # 设置
        settings_action = QAction("设置", menu)
        settings_action.triggered.connect(self.show_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        # 退出
        quit_action = QAction("退出", menu)
        quit_action.triggered.connect(self.quit_app)
        menu.addAction(quit_action)

        self.tray_icon.setContextMenu(menu)

        # 双击导出
        self.tray_icon.activated.connect(self.on_tray_activated)

        # 显示托盘
        self.tray_icon.show()

    def on_tray_activated(self, reason):
        """托盘图标被点击"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_settings()

    def export_clipboard(self):
        """导出剪贴板内容（线程安全，通过信号在主线程执行）"""
        # 使用 Qt 信号确保在主线程中执行
        self.export_signal.emit()

    def _do_export(self):
        """实际执行导出操作（在主线程中运行）"""
        content = ClipboardUtil.get_clipboard_content()

        if not content:
            self._show_message("提示", "剪贴板为空，没有可导出的内容")
            return

        content_type = content.get('type')

        # 确定文件类型 - 使用英文避免编码问题
        if content_type == 'text':
            file_filter = "Text Files (*.txt);;All Files (*.*)"
        else:
            file_filter = "PNG Images (*.png);;JPEG Images (*.jpg);;All Files (*.*)"

        # 获取默认文件名
        default_name = ClipboardUtil.get_default_filename(content_type)

        # 打开保存对话框
        file_path, selected_filter = QFileDialog.getSaveFileName(
            None,
            "Save File",
            os.path.join(self.settings.get_export_dir(), default_name),
            file_filter
        )

        if file_path:
            if ClipboardUtil.export_to_file(content, file_path):
                self._show_message("导出成功", f"已保存到:\n{os.path.basename(file_path)}")
            else:
                self._show_message("导出失败", "无法保存文件")

    def show_settings(self):
        """显示设置对话框"""
        dialog = SettingsDialog(self.settings)
        dialog.exec()

    def _show_message(self, title, message):
        """显示通知"""
        if self.settings.get_show_notification():
            self.tray_icon.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, 3000)

    def quit_app(self):
        """退出应用"""
        self.tray_icon.hide()
        self.app.quit()

    def run(self):
        """运行应用"""
        # 显示启动提示
        self._show_message(
            "ClipExport",
            f"程序已启动\n快捷键: {self.settings.get_hotkey()}"
        )

        sys.exit(self.app.exec())


def main():
    """主函数"""
    app = TrayApp()
    app.run()


if __name__ == "__main__":
    main()
