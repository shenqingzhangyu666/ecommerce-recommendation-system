@echo off
chcp 65001 >nul 2>&1
cd /d %~dp0
title 电商推荐系统启动

echo ========================================
echo   电商推荐系统启动脚本
echo   基于GRU4Rec深度学习模型融合Redis
echo ========================================
echo.

echo [1/5] 检查当前目录...
if not exist "manage.py" (
    echo [错误] 未找到manage.py文件，请确保在项目根目录运行此脚本
    pause
    exit /b 1
)
echo [OK] 当前目录正确

echo.
echo [2/5] 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] Python未安装或未添加到PATH
    pause
    exit /b 1
)
python --version
echo [OK] Python环境正常

echo.
echo [3/5] 检查Redis服务（可选）...
where redis-cli >nul 2>&1
if %errorlevel% equ 0 (
    redis-cli ping >nul 2>&1
    if %errorlevel% equ 0 (
        echo [OK] Redis服务正在运行
    ) else (
        echo [警告] Redis服务未运行
        echo 提示：推荐功能和购物车需要Redis，但系统仍可运行
    )
) else (
    echo [警告] 未找到redis-cli命令
    echo 提示：推荐功能和购物车需要Redis，但系统仍可运行
)

echo.
echo [4/5] 检查数据库...
if exist "db.sqlite3" (
    echo [OK] 数据库文件存在
) else (
    echo [提示] 数据库文件不存在，将自动创建
)

echo.
echo [5/5] 启动Django服务器...
echo.
echo ========================================
echo   服务器启动中...
echo ========================================
echo.
echo 访问地址：
echo   首页: http://127.0.0.1:8000
echo   管理后台: http://127.0.0.1:8000/admin
echo.
echo 按 Ctrl+C 停止服务器
echo ========================================
echo.

start http://127.0.0.1:8000

python manage.py runserver

if %errorlevel% neq 0 (
    echo.
    echo [错误] 服务器启动失败
    echo.
    echo 可能的原因：
    echo 1. 端口8000被占用，请关闭占用程序或使用其他端口
    echo 2. 数据库未迁移，请运行: python manage.py migrate
    echo 3. 依赖包未安装，请运行: pip install -r requirements.txt
    echo.
    pause
)

