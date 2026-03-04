@echo off
chcp 65001 >nul
echo ========================================
echo ClipExport - 打包为EXE (PyQt6版)
echo ========================================
echo.
echo 安装依赖...
pip install -r requirements.txt
echo.
echo 开始打包...
pyinstaller --onefile --windowed --name ClipExport --distpath . main.py
echo.
echo 打包完成！
echo 可执行文件位于当前目录: ClipExport.exe
pause
