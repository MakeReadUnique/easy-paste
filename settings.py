# -*- coding: utf-8 -*-
"""设置管理模块"""
import os
import json
from PyQt6.QtCore import QSettings


class Settings:
    """设置管理类"""

    DEFAULT_HOTKEY = "Ctrl+Shift+E"
    DEFAULT_EXPORT_DIR = os.path.expanduser("~/Desktop")

    def __init__(self):
        self.settings = QSettings("ClipExport", "ClipExport")
        self._init_defaults()

    def _init_defaults(self):
        """初始化默认值"""
        if not self.settings.contains("hotkey"):
            self.settings.setValue("hotkey", self.DEFAULT_HOTKEY)
        if not self.settings.contains("exportDir"):
            self.settings.setValue("exportDir", self.DEFAULT_EXPORT_DIR)
        if not self.settings.contains("autoExport"):
            self.settings.setValue("autoExport", False)
        if not self.settings.contains("showNotification"):
            self.settings.setValue("showNotification", True)

    def get_hotkey(self):
        """获取快捷键"""
        return self.settings.value("hotkey", self.DEFAULT_HOTKEY)

    def set_hotkey(self, hotkey):
        """设置快捷键"""
        self.settings.setValue("hotkey", hotkey)

    def get_export_dir(self):
        """获取导出目录"""
        return self.settings.value("exportDir", self.DEFAULT_EXPORT_DIR)

    def set_export_dir(self, directory):
        """设置导出目录"""
        self.settings.setValue("exportDir", directory)

    def get_auto_export(self):
        """获取自动导出设置"""
        return self.settings.value("autoExport", False, type=bool)

    def set_auto_export(self, auto):
        """设置自动导出"""
        self.settings.setValue("autoExport", auto)

    def get_show_notification(self):
        """获取通知设置"""
        return self.settings.value("showNotification", True, type=bool)

    def set_show_notification(self, show):
        """设置通知"""
        self.settings.setValue("showNotification", show)

    def get_all_settings(self):
        """获取所有设置"""
        return {
            'hotkey': self.get_hotkey(),
            'exportDir': self.get_export_dir(),
            'autoExport': self.get_auto_export(),
            'showNotification': self.get_show_notification()
        }
