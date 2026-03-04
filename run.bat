@echo off
chcp 65001 >nul
echo ========================================
echo ClipExport - 剪贴板导出工具 (PyQt6版)
echo ========================================
echo.
echo 安装依赖...
pip install -r requirements.txt
echo.
echo 运行程序...
python main.py
pause
