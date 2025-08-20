@echo off
chcp 65001 >nul
title AI Guide 后端服务

echo ========================================
echo    AI Guide 智能地图导航系统 - 后端
echo ========================================
echo.

echo 正在检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.7+
    pause
    exit /b 1
)

echo 正在检查依赖包...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖包...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo 错误: 依赖包安装失败
        pause
        exit /b 1
    )
)

echo.
echo 正在启动后端服务...
echo 服务地址: http://localhost:5000
echo 按 Ctrl+C 停止服务
echo.

python run_backend.py

pause 