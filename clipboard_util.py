# -*- coding: utf-8 -*-
"""剪贴板工具模块"""
import os
from datetime import datetime
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import QBuffer, QIODevice


class ClipboardUtil:
    """剪贴板工具类"""

    @staticmethod
    def get_clipboard_content():
        """获取剪贴板内容，返回字典包含类型和内容"""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        clipboard = app.clipboard()

        # 优先检查图片
        image = clipboard.image()
        if not image.isNull():
            return {
                'type': 'image',
                'content': image,
                'format': 'png'
            }

        # 检查文本
        text = clipboard.text()
        if text:
            return {
                'type': 'text',
                'content': text,
                'format': 'txt'
            }

        return None

    @staticmethod
    def has_content():
        """检查剪贴板是否有内容"""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        clipboard = app.clipboard()

        # 检查图片
        if not clipboard.image().isNull():
            return True

        # 检查文本
        if clipboard.text():
            return True

        return False

    @staticmethod
    def get_text():
        """获取剪贴板文本"""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        clipboard = app.clipboard()
        return clipboard.text()

    @staticmethod
    def get_image():
        """获取剪贴板图片"""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        clipboard = app.clipboard()
        image = clipboard.image()
        if image.isNull():
            return None
        return image

    @staticmethod
    def export_to_file(content_info, file_path):
        """导出内容到文件"""
        content_type = content_info.get('type')

        if content_type == 'text':
            text = content_info.get('content', '')
            # 尝试UTF-8，失败则用GBK
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(text)
            except UnicodeEncodeError:
                with open(file_path, 'w', encoding='gbk') as f:
                    f.write(text)
            return True

        elif content_type == 'image':
            image = content_info.get('content')
            if isinstance(image, QImage):
                if image.save(file_path):
                    return True
            elif isinstance(image, QPixmap):
                if image.save(file_path):
                    return True

        return False

    @staticmethod
    def get_default_filename(content_type):
        """获取默认文件名"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if content_type == 'text':
            return f"clipboard_{timestamp}.txt"
        elif content_type == 'image':
            return f"clipboard_{timestamp}.png"
        return f"clipboard_{timestamp}"
