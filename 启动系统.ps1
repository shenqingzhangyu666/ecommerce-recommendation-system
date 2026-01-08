# 电商推荐系统启动脚本 (PowerShell版本)
$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  电商推荐系统启动脚本" -ForegroundColor Cyan
Write-Host "  基于GRU4Rec深度学习模型融合Redis" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查当前目录
Write-Host "[1/5] 检查当前目录..." -ForegroundColor Yellow
if (-not (Test-Path "manage.py")) {
    Write-Host "[错误] 未找到manage.py文件，请确保在项目根目录运行此脚本" -ForegroundColor Red
    Read-Host "按Enter键退出"
    exit 1
}
Write-Host "[OK] 当前目录正确" -ForegroundColor Green

# 检查Python
Write-Host ""
Write-Host "[2/5] 检查Python环境..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host $pythonVersion
    Write-Host "[OK] Python环境正常" -ForegroundColor Green
} catch {
    Write-Host "[错误] Python未安装或未添加到PATH" -ForegroundColor Red
    Read-Host "按Enter键退出"
    exit 1
}

# 检查Redis
Write-Host ""
Write-Host "[3/5] 检查Redis服务（可选）..." -ForegroundColor Yellow
try {
    $redisCheck = redis-cli ping 2>&1
    if ($redisCheck -eq "PONG") {
        Write-Host "[OK] Redis服务正在运行" -ForegroundColor Green
    } else {
        Write-Host "[警告] Redis服务未运行" -ForegroundColor Yellow
        Write-Host "提示：推荐功能和购物车需要Redis，但系统仍可运行" -ForegroundColor Yellow
    }
} catch {
    Write-Host "[警告] 未找到redis-cli命令" -ForegroundColor Yellow
    Write-Host "提示：推荐功能和购物车需要Redis，但系统仍可运行" -ForegroundColor Yellow
}

# 检查数据库
Write-Host ""
Write-Host "[4/5] 检查数据库..." -ForegroundColor Yellow
if (Test-Path "db.sqlite3") {
    Write-Host "[OK] 数据库文件存在" -ForegroundColor Green
} else {
    Write-Host "[提示] 数据库文件不存在，将自动创建" -ForegroundColor Yellow
}

# 启动服务器
Write-Host ""
Write-Host "[5/5] 启动Django服务器..." -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  服务器启动中..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "访问地址：" -ForegroundColor Green
Write-Host "  首页: http://127.0.0.1:8000" -ForegroundColor White
Write-Host "  管理后台: http://127.0.0.1:8000/admin" -ForegroundColor White
Write-Host ""
Write-Host "按 Ctrl+C 停止服务器" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 自动打开浏览器
Start-Process "http://127.0.0.1:8000"

# 启动Django服务器
python manage.py runserver




